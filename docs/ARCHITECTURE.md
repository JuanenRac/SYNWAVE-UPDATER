# SYNWAVE-UPDATER architecture

Finds, installs and updates the SYNWAVE repositories on a computer, one project at a time, from the command line or a window in eight languages.

It reads the manifest each repository publishes, builds a candidate in a staging folder and only then puts it in place, keeping backups to go back to.

Flow: GitHub (manifests and signed tags) -> SYNWAVE-UPDATER (verify, build, promote) -> Workspace (checkouts).

## Today

The engine, the command line and the windows are written and tried only with automated tests. The public release key is pinned, but no SYNWAVE repository has a release yet, so the default release channel has nothing to install. The development channel, chosen by hand, follows the main branch and warns about unsigned commits.

![Architecture](../images/architecture.svg)
