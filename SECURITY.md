# Security Policy

## Reporting a vulnerability

Please use GitHub's private vulnerability reporting feature for this repository.
Do not open a public issue for an unpatched vulnerability or include production
credentials, proprietary documents, personal data, or exploit details in public
discussion.

## Data safety

This is a public evaluation project. Only synthetic, licensed, or properly
de-identified content should be committed. Generated reports may contain the
input, response, and metadata supplied by the dataset; review them before
sharing.

Ragas mode sends evaluation content to the configured model and embedding
provider. Operators are responsible for confirming provider access controls,
retention, regional processing, and contractual requirements.

## Credential handling

- Pass evaluator credentials through environment variables or a secret manager.
- Never commit `.env` files, keys, tokens, or provider traces.
- Do not expose secrets to untrusted pull-request workflows.
- Rotate any credential that is accidentally disclosed.

## Supported versions

Until the project reaches a stable release, security fixes are applied to the
latest commit on the default branch.
