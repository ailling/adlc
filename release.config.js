// semantic-release: makes the version tag after every merge, if its number agrees with VERSION (guide/versioning.md).
// 'task tag' runs it. GitHub does that after every push to these branches; on your own computer it only shows what it would do.

const { readFileSync } = require('node:fs');

// Stops before the tag is made. A person then repairs VERSION or finds the commit with the wrong type.
function verifyRelease(_, { nextRelease }) {
  const file = readFileSync('VERSION', 'utf8').trim();
  const commits = nextRelease.version.split('-')[0];
  if (file !== commits) {
    throw new Error(`no tag: the commits lead to ${commits}, but VERSION says ${file}. A person has to look at this.`);
  }
}

module.exports = {
  branches: [
    'main', // 1.3.0
    // The same channel for both, on purpose. The first candidate is on the same commit as a build of dev, and semantic-release then
    // reads the channel of only one of the two tags. With different channels it forgets rc.1, and fails when it has to make rc.2.
    { name: 'release/*', prerelease: 'rc', channel: 'test' }, // 1.3.0-rc.1
    { name: 'dev', prerelease: 'dev', channel: 'test' }, // 1.3.0-dev.1
  ],
  plugins: [
    // which part goes up: the same rules as commitlint, so feat, fix, perf and "!"
    ['@semantic-release/commit-analyzer', { preset: 'conventionalcommits' }],
    // the number without -dev.1 or -rc.1 has to be the one in VERSION
    { verifyRelease },
  ],
};
