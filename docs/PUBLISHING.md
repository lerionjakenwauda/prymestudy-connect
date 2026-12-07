# Publishing PrymeStudy Connect packages

This document covers the registry steps for a tagged PrymeStudy Connect SDK release.

The public protocol and SDK source live in this repository. Production access to PrymeStudy remains separately approval-gated through the production-readiness and partner-certification process.

## Release order

1. Merge the prepared release commit to `main`.
2. Confirm **Connect CI** and **Connect Security** are green on the exact main commit.
3. Create and push the version tag, for example `v1.0.1`.
4. Wait for **Connect Release** to create the GitHub release and checksummed artifacts.
5. Publish npm and PyPI packages from the exact tag using **Publish Connect Packages**.
6. Submit/refresh the Composer package on Packagist using this repository.
7. Test all public install commands from empty projects.
8. Run the matching PrymeStudy server deployment and partner-certification gates before enabling any production institution.

## Git tag and GitHub release

The release workflow runs only from an immutable semantic-version tag:

```bash
git switch main
git pull --ff-only origin main
git tag -a v1.0.1 -m "PrymeStudy Connect v1.0.1"
git push origin v1.0.1
```

The tag triggers `.github/workflows/release.yml`, which verifies package versions and changelog state, reruns security/test gates, builds the PHP/TypeScript/Python artifacts, generates SHA-256 checksums, creates provenance attestations and creates the GitHub release.

Do not retag an existing release version.

## npm

Package:

```text
@prymestudy/connect
```

The TypeScript package metadata is in `sdk/typescript/package.json`.

For the existing public package, sign in to npm as an authorized maintainer and open package Settings → Trusted publishing. Register GitHub Actions with owner `lerionjakenwauda`, repository `prymestudy-connect`, workflow `publish-packages.yml`, and no environment name. Allow `npm publish` if prompted. Run **Publish Connect Packages** from `main` for the released version with package `npm`. No long-lived npm token is required.

After publication, verify from a clean directory:

```bash
mkdir connect-node-smoke && cd connect-node-smoke
npm init -y
npm install @prymestudy/connect@1.0.1
node -e "import('@prymestudy/connect').then(() => console.log('ok'))"
```

The publishing job uses OIDC with npm 11.5.1 or later and Node 24. Protect the main branch and restrict publishing workflow access.

## PyPI

Package:

```text
prymestudy-connect
```

The Python package metadata is in `sdk/python/pyproject.toml`.

Before the first publication, register a pending trusted publisher at https://pypi.org/manage/account/publishing/ with project `prymestudy-connect`, GitHub owner `lerionjakenwauda`, repository `prymestudy-connect`, workflow `publish-packages.yml`, and no environment name. Run **Publish Connect Packages** from `main` for the released version with package `pypi`. The workflow uses job-scoped OIDC permissions and no PyPI API token.

After publication, verify from a clean virtual environment:

```bash
python -m venv .venv
# activate the environment for your shell
python -m pip install --upgrade pip
pip install prymestudy-connect==1.0.1
python -c "import prymestudy_connect; print('ok')"
```

After the first successful publication, the pending publisher becomes active. Protect the main branch and restrict who can run publishing workflows.

## Packagist / Composer

Package:

```text
prymestudy/connect
```

The repository root now contains the Composer package metadata required by Packagist. The PSR-4 autoloader maps the public namespace to `sdk/php/src/`.

For the first publication:

1. Sign in to Packagist.
2. Submit:

```text
https://github.com/lerionjakenwauda/prymestudy-connect
```

3. Confirm Packagist detects the package name `prymestudy/connect`.
4. Enable the GitHub/Packagist update hook if desired so future Git tags update automatically.

After Packagist has indexed `v1.0.1`, verify from a clean project:

```bash
mkdir connect-php-smoke && cd connect-php-smoke
composer init --no-interaction --name=prymestudy/connect-smoke
composer require prymestudy/connect:^1.0
php -r "require 'vendor/autoload.php'; echo class_exists('PrymeStudy\\Connect\\ConnectClient') ? 'ok' : 'missing';"
```

## Registry smoke-test gate

Do not announce registry installation until all three commands succeed from clean external projects:

```bash
npm install @prymestudy/connect@1.0.1
composer require prymestudy/connect:^1.0
pip install prymestudy-connect==1.0.1
```

A GitHub release by itself does not prove the public registries are usable.

## Production boundary

Publishing SDK packages does not grant an institution production access.

Production still requires:

- the matching PrymeStudy server candidate to be deployed;
- Connect server CI and security gates;
- TLS/domain verification;
- sandbox integration certification;
- exact academic coverage validation;
- central PrymeStudy approval;
- a controlled production smoke test.

See `docs/PRODUCTION_READINESS.md` and the private PrymeStudy Web deployment runbook for the final go/no-go process.
