#!/usr/bin/env python3
"""Collect real GitHub numbers for the profile visuals.

Uses the authenticated `gh` CLI. Writes assets/profile-data.json.
Nothing here is estimated: every value comes from the API responses.
"""
import json
import subprocess
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

USER = 'gurugetnm'
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'profile-data.json'


def gh(*args):
    result = subprocess.run(['gh', *args], capture_output=True, text=True, check=True)
    return result.stdout


def graphql(query, **variables):
    args = ['api', 'graphql', '-f', f'query={query}']
    for key, value in variables.items():
        args += ['-f', f'{key}={value}']
    return json.loads(gh(*args))['data']


PROFILE_Q = '''
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      nodes { name isPrivate stargazerCount primaryLanguage { name }
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } } } }
    }
  }
}'''

YEAR_Q = '''
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalPullRequestReviewContributions
      totalRepositoriesWithContributedCommits
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}'''


def year_window(year):
    return f'{year}-01-01T00:00:00Z', f'{year}-12-31T23:59:59Z'


def main():
    profile = graphql(PROFILE_Q, login=USER)['user']
    created = datetime.fromisoformat(profile['createdAt'].replace('Z', '+00:00'))
    repos = profile['repositories']['nodes']
    public = [r for r in repos if not r['isPrivate']]

    language_bytes = Counter()
    for repo in public:
        for edge in repo['languages']['edges']:
            language_bytes[edge['node']['name']] += edge['size']

    today = datetime.now(timezone.utc).date()
    days = {}
    totals = Counter()
    per_year = {}
    for year in range(created.year, today.year + 1):
        start, end = year_window(year)
        collection = graphql(YEAR_Q, login=USER, **{'from': start, 'to': end})['user']['contributionsCollection']
        for week in collection['contributionCalendar']['weeks']:
            for day in week['contributionDays']:
                days[day['date']] = day['contributionCount']
        per_year[year] = collection['contributionCalendar']['totalContributions']
        for key in ('totalCommitContributions', 'totalPullRequestContributions',
                    'totalIssueContributions', 'totalPullRequestReviewContributions'):
            totals[key] += collection[key]
        if year == today.year:
            this_year = collection

    # Streaks. Today counts only if it already has contributions, so an
    # ongoing streak is not broken by the hours left in the day.
    ordered = sorted(days)
    longest = current = 0
    longest_range = current_range = (None, None)
    run_start = None
    for day in ordered:
        if days[day] > 0:
            run_start = run_start or day
            run = (date.fromisoformat(day) - date.fromisoformat(run_start)).days + 1
            if run > longest:
                longest, longest_range = run, (run_start, day)
        else:
            run_start = None
    cursor = today
    if days.get(cursor.isoformat(), 0) == 0:
        cursor -= timedelta(days=1)
    end_of_streak = cursor
    while days.get(cursor.isoformat(), 0) > 0:
        current += 1
        cursor -= timedelta(days=1)
    if current:
        current_range = ((cursor + timedelta(days=1)).isoformat(), end_of_streak.isoformat())

    data = {
        'generated_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'user': USER,
        'joined': created.date().isoformat(),
        'followers': profile['followers']['totalCount'],
        'repositories': {
            'total_nonfork': len(repos),
            'public_nonfork': len(public),
            'private_nonfork': len(repos) - len(public),
        },
        'stars_earned': sum(r['stargazerCount'] for r in repos),
        'this_year': {
            'year': today.year,
            'commits': this_year['totalCommitContributions'],
            'pull_requests': this_year['totalPullRequestContributions'],
            'issues': this_year['totalIssueContributions'],
            'reviews': this_year['totalPullRequestReviewContributions'],
            'repositories_contributed_to': this_year['totalRepositoriesWithContributedCommits'],
            'contributions': this_year['contributionCalendar']['totalContributions'],
        },
        'all_time': {
            'contributions': sum(per_year.values()),
            'commits': totals['totalCommitContributions'],
            'pull_requests': totals['totalPullRequestContributions'],
            'issues': totals['totalIssueContributions'],
            'reviews': totals['totalPullRequestReviewContributions'],
            'by_year': per_year,
        },
        'streaks': {
            'current_days': current,
            'current_range': current_range,
            'longest_days': longest,
            'longest_range': longest_range,
            'active_days': sum(1 for d in days.values() if d > 0),
        },
        'languages_by_bytes': dict(language_bytes.most_common()),
        'primary_language_counts': dict(Counter(
            r['primaryLanguage']['name'] for r in public if r['primaryLanguage']).most_common()),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=2) + '\n')
    print(json.dumps(data, indent=2))


if __name__ == '__main__':
    main()
