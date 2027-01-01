// The rules for commit messages, explained in guide/commit-messages.md.
// 'task lint' runs them on every commit that is not on GitHub's main yet.

// These types lead to a new version, so each needs a ticket that says why.
const NEEDS_TICKET = ['feat', 'fix', 'perf'];

module.exports = {
  // the standard rules: type(scope): subject, lower-case start, no full stop, at most 100 characters
  extends: ['@commitlint/config-conventional'],
  // by default commitlint lets git's own "Merge branch ..." and "Revert ..." messages through; we do not
  defaultIgnores: false,
  rules: {
    'type-enum': [2, 'always', [
      'feat', 'fix', 'perf', 'docs', 'test', 'refactor', 'build', 'ci', 'chore', 'revert',
    ]],
    'ticket': [2, 'always'],
  },
  plugins: [{
    rules: {
      'ticket': ({ type, scope }) => [
        !NEEDS_TICKET.includes(type) || /^APP-\d+$/.test(scope || ''),
        `${type} needs a ticket: ${type}(APP-123): what changed`,
      ],
    },
  }],
};
