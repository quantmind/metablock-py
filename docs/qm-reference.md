# qm commands

Every command of [`qm`](qm.md), generated from the API spec. An option in
bold is required.

## accounts

### create-account

Create an account.

```
qm accounts create-account [OPTIONS]
```

| Option | Description |
|---|---|
| **`--provider`** | Provider the account is held with |
| `--provider-account-id` | Account id given by the provider |
| `--provider-account-name` | Account name given by the provider |
| `--demo` | Demo account if true |

### delete-account

Delete an account.

```
qm accounts delete-account <ACCOUNT_ID>
```

| Option | Description |
|---|---|
| `ACCOUNT_ID` | Account unique ID |

### delete-api-key

Delete an api key.

```
qm accounts delete-api-key <ACCOUNT_ID> <NAME>
```

| Option | Description |
|---|---|
| `ACCOUNT_ID` | Account unique ID |
| `NAME` | Api key name |

### get-account

Get an account.

```
qm accounts get-account <ACCOUNT_ID>
```

| Option | Description |
|---|---|
| `ACCOUNT_ID` | Account unique ID |

### get-accounts

List accounts.

```
qm accounts get-accounts [OPTIONS]
```

| Option | Description |
|---|---|
| `--provider` | Provider id |
| `--status` | Status. One of: unspecified, unconfirmed, active, inactive, closed, waiting_list |
| `--limit` | Limit the number of results |
| `--cursor` | Cursor for pagination, use the x-cursor header from the previous response |

### get-api-keys

List the api keys of an account.

```
qm accounts get-api-keys <ACCOUNT_ID>
```

| Option | Description |
|---|---|
| `ACCOUNT_ID` | Account unique ID |

### update-account

Update an account.

```
qm accounts update-account <ACCOUNT_ID> [OPTIONS]
```

| Option | Description |
|---|---|
| `ACCOUNT_ID` | Account unique ID |
| `--provider-account-id` | Account id given by the provider |
| `--provider-account-name` | Account name given by the provider |
| `--demo` | Demo account if true |
| `--status` | Account status. One of: unspecified, unconfirmed, active, inactive, closed, waiting_list |

### upsert-api-key

Store an api key.

```
qm accounts upsert-api-key <ACCOUNT_ID> [OPTIONS]
```

| Option | Description |
|---|---|
| `ACCOUNT_ID` | Account unique ID |
| **`--name`** | Key name, unique in the account |
| **`--payload`** | Credentials, as described by the api_key_schema of the provider |
| `--demo` | Key of a demo account if true |

## countries

### get-countries

List of countries.

```
qm countries get-countries [OPTIONS]
```

| Option | Description |
|---|---|
| `--search` | Search string to match country names (fuzzy search) |
| `--alpha-2` | Search string to match country alpha-2 codes |
| `--alpha-3` | Search string to match country alpha-3 codes |

## exchanges

### get-exchange

Get an exchange.

```
qm exchanges get-exchange <EXCHANGE>
```

| Option | Description |
|---|---|
| `EXCHANGE` |  |

### get-exchanges

List exchanges.

```
qm exchanges get-exchanges [OPTIONS]
```

| Option | Description |
|---|---|
| `--limit` | Limit the number of results |
| `--cursor` |  |
| `--search` |  |

## ohlc

### ohlc-history

Historical OHLC for a security.

```
qm ohlc ohlc-history <SECURITY_ID> [OPTIONS]
```

| Option | Description |
|---|---|
| `SECURITY_ID` |  |
| **`--interval-seconds`** | Bar interval in seconds |
| `--ohlc-type` | One of: unspecified, trade, book, basis |
| `--start` | Inclusive lower bound (ISO 8601) |
| `--end` | Exclusive upper bound (ISO 8601) |
| `--format` | One of: json, csv, parquet |
| `--limit` |  |
| `--cursor` |  |

## orgs

### create-org

Create a new organization.

```
qm orgs create-org [OPTIONS]
```

| Option | Description |
|---|---|
| **`--email`** | Email address of the organization |
| **`--short-name`** | Org unique short name - must be a slug |
| `--full-name` | Full name of the organization |
| `--registered-name` | Registered name of the organization |
| `--registration-number` | Registration number of the organization |
| `--status` | One of: unspecified, unconfirmed, active, inactive, closed, waiting_list |
| `--country` | Country of the organization as an ISO 3166-1 alpha-2 code |
| `--address` | Address of the organization |
| `--website` | Website of the organization |

### create-org-app

Create an organization app.

```
qm orgs create-org-app <ORG_ID_OR_NAME> [OPTIONS]
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| **`--name`** | Name of the app - must be a slug |
| `--role` | Id or name of the role granted to the app, which is what makes it a member. It must be a role of the organization creating the app. |

### create-org-app-identity

Add an identity to an organization app.

```
qm orgs create-org-app-identity <ORG_ID_OR_NAME> <APP_ID> [OPTIONS]
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| `APP_ID` | ID of the app |
| **`--provider`** | Identity provider issuing the tokens of the identity. One of: aws, eks, github, metablock |
| **`--subject`** | Exact subject of the tokens, such as the ARN of an IAM role, a service account or a GitHub repository. For the `metablock` provider it is the ID of the app |

### create-org-app-token

Issue a token for an organization app.

```
qm orgs create-org-app-token <ORG_ID_OR_NAME> <APP_ID>
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| `APP_ID` | ID of the app |

### create-org-invite

Invite someone to join the organization.

```
qm orgs create-org-invite <ORG_ID_OR_NAME> [OPTIONS]
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| **`--email`** | Email address to invite |
| `--role` | Id or name of the role the invitee is granted when accepting, which is what makes them a member. It must be a role of the organization sending the invite. Further roles can be granted once they have joined. |
| `--message` | Optional note from the inviter, included in the email |

### create-org-role

Create an organization role.

```
qm orgs create-org-role <ORG_ID_OR_NAME> [OPTIONS]
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| `--description` | Role description |
| `--permissions` | List of permissions for this role |
| **`--name`** | Role name - must be a slug, unique within the organization |

### delete-org-app

Delete an organization app.

```
qm orgs delete-org-app <ORG_ID_OR_NAME> <APP_ID>
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| `APP_ID` | ID of the app |

### delete-org-app-identity

Remove an identity of an organization app.

```
qm orgs delete-org-app-identity <ORG_ID_OR_NAME> <APP_ID> <IDENTITY_ID>
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| `APP_ID` | ID of the app |
| `IDENTITY_ID` | ID of the identity |

### delete-org-role

Delete an organization role.

```
qm orgs delete-org-role <ORG_ID_OR_NAME> <ROLE_ID_OR_NAME>
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| `ROLE_ID_OR_NAME` | Role ID or name |

### exchange-identity-token

Exchange an identity token for a session.

```
qm orgs exchange-identity-token [OPTIONS]
```

| Option | Description |
|---|---|
| **`--token`** | Token an identity provider issued to the workload, for the audience of the API |

### exchange-login-code

Exchange a login code for an API token.

```
qm orgs exchange-login-code [OPTIONS]
```

| Option | Description |
|---|---|
| **`--code`** | Code to exchange for an API token, valid once |
| **`--code-verifier`** | Random secret whose hash was sent when the login was approved |

### get-org

Get an organization.

```
qm orgs get-org <ORG_ID_OR_NAME>
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |

### get-org-app

Retrieve an organization app.

```
qm orgs get-org-app <ORG_ID_OR_NAME> <APP_ID>
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| `APP_ID` | ID of the app |

### get-org-app-identities

Retrieve the identities of an organization app.

```
qm orgs get-org-app-identities <ORG_ID_OR_NAME> <APP_ID>
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| `APP_ID` | ID of the app |

### get-org-apps

Retrieve organization apps.

```
qm orgs get-org-apps <ORG_ID_OR_NAME> [OPTIONS]
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| `--role` | Filter by role name |
| `--status` | Filter by member account status. One of: unspecified, unconfirmed, active, inactive, closed, waiting_list |
| `--search` | Search query |
| `--cursor` | Cursor for pagination, use the x-cursor header from the previous response |
| `--limit` | Limit the number of results |

### get-org-invites

Retrieve organization invitations.

```
qm orgs get-org-invites <ORG_ID_OR_NAME> [OPTIONS]
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| `--status` | Filter by invitation status. One of: pending, accepted, revoked, expired |
| `--search` | Search query |
| `--cursor` | Cursor for pagination, use the x-cursor header from the previous response |
| `--limit` | Limit the number of results |

### get-org-members

Retrieve organization members.

```
qm orgs get-org-members <ORG_ID_OR_NAME> [OPTIONS]
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| `--role` | Filter by role name |
| `--status` | Filter by member account status. One of: unspecified, unconfirmed, active, inactive, closed, waiting_list |
| `--search` | Search query |
| `--cursor` | Cursor for pagination, use the x-cursor header from the previous response |
| `--limit` | Limit the number of results |

### get-org-role

Get an organization role.

```
qm orgs get-org-role <ORG_ID_OR_NAME> <ROLE_ID_OR_NAME>
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| `ROLE_ID_OR_NAME` | Role ID or name |

### get-org-roles

Retrieve organization roles.

```
qm orgs get-org-roles <ORG_ID_OR_NAME>
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |

### revoke-org-invite

Revoke an invitation.

```
qm orgs revoke-org-invite <ORG_ID_OR_NAME> <INVITE_ID>
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| `INVITE_ID` | Invite ID |

### update-org

Update an organization.

```
qm orgs update-org <ORG_ID_OR_NAME> [OPTIONS]
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| `--email` | Email address of the organization |
| `--full-name` | Full name of the organization |
| `--registered-name` | Registered name of the organization |
| `--registration-number` | Registration number of the organization |
| `--country` | Country of the organization as an ISO 3166-1 alpha-2 code |
| `--address` | Address of the organization |
| `--website` | Website of the organization |
| `--login-days` | Days a command line login of a member lasts. The shortest among the organizations of the member applies |

### update-org-role

Update an organization role.

```
qm orgs update-org-role <ORG_ID_OR_NAME> <ROLE_ID_OR_NAME> [OPTIONS]
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| `ROLE_ID_OR_NAME` | Role ID or name |
| `--description` | Role description |
| `--permissions` | List of permissions for this role |

### upload-org-logo

Upload the organization logo.

```
qm orgs upload-org-logo <ORG_ID_OR_NAME> [OPTIONS]
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |
| **`--file`** | The image to use as logo |

## providers

### get-provider

Get a provider.

```
qm providers get-provider <PROVIDER_ID>
```

| Option | Description |
|---|---|
| `PROVIDER_ID` | Provider id, such as fmp |

### get-providers

List providers.

```
qm providers get-providers [OPTIONS]
```

| Option | Description |
|---|---|
| `--kind` | Provider kind. One of: unspecified, exchange, broker, data, ai |
| `--search` | Search id and description |
| `--limit` | Limit the number of results |
| `--cursor` | Cursor for pagination, use the x-cursor header from the previous response |

## securities

### get-figi-securities

Search of securities from Open FIGI.

```
qm securities get-figi-securities [OPTIONS]
```

| Option | Description |
|---|---|
| `--query` |  |
| `--currency` |  |
| `--security-type` |  |
| `--start` |  |

### get-securities

List of securities.

```
qm securities get-securities [OPTIONS]
```

| Option | Description |
|---|---|
| `--id` | Internal Security ID |
| `--exchange` | Exchanges |
| `--name` |  |
| `--tradable` |  |
| `--inverse` |  |
| `--quanto` |  |
| `--security-type` | Security types. One of: unspecified, spot, margin, perpetual, future, index, option, rate, binary_option, one_touch |
| `--asset-class` | Asset classes. One of: unspecified, crypto, forex, commodity, equity, bond, index |
| `--asset` | Asset codes |
| `--quote` | Asset codes |
| `--search` |  |
| `--cursor` |  |
| `--limit` | Limit the number of results |

### get-security

Get one security.

```
qm securities get-security <SECURITY_ID>
```

| Option | Description |
|---|---|
| `SECURITY_ID` |  |

## strategies

### create-strategy

Create a strategy.

```
qm strategies create-strategy [OPTIONS]
```

| Option | Description |
|---|---|
| **`--name`** | Name of the strategy, unique in the organization |
| **`--params`** | Type and parameters of the strategy |
| `--active` | Whether the strategy trades |
| `--security-filters` | Filters selecting the securities the strategy trades |
| `--account-ids` | Ids of the accounts of the organization the strategy trades with |

### delete-strategy

Delete a strategy.

```
qm strategies delete-strategy <STRATEGY_ID>
```

| Option | Description |
|---|---|
| `STRATEGY_ID` | Id of the strategy |

### get-strategies

List strategies.

```
qm strategies get-strategies
```

### get-strategy

Fetch a strategy.

```
qm strategies get-strategy <STRATEGY_ID> [OPTIONS]
```

| Option | Description |
|---|---|
| `STRATEGY_ID` | Id of the strategy |
| `--version` | Number of the version, the current one when left out |

### update-strategy

Update a strategy.

```
qm strategies update-strategy <STRATEGY_ID> [OPTIONS]
```

| Option | Description |
|---|---|
| `STRATEGY_ID` | Id of the strategy |
| `--params` | Type and parameters of the strategy, replaced as a whole |
| `--active` | Whether the strategy trades |
| `--security-filters` | Filters selecting the securities the strategy trades, replaced as a whole |
| `--account-ids` | Ids of the accounts of the organization the strategy trades with |

## tickers

### get-tickers

List tickers.

```
qm tickers get-tickers [OPTIONS]
```

| Option | Description |
|---|---|
| `--asset-class` | Asset class. One of: unspecified, crypto, forex, commodity, equity, bond, index |
| `--search` | Search code and description |
| `--limit` | Limit the number of results |
| `--cursor` | Cursor for pagination, use the x-cursor header from the previous response |

### tickers-timeseries

Daily time series of tickers.

```
qm tickers tickers-timeseries [OPTIONS]
```

| Option | Description |
|---|---|
| **`--tickers`** | Comma separated tickers, each a code such as it10y or a code and its provider such as it10y:cnbc |
| `--start` | First day included |
| `--end` | Last day included |
| `--format` | One of: json, csv, parquet |
| `--limit` |  |
| `--cursor` | Cursor for pagination, use the x-cursor header from the previous response |

## user

### accept-user-invite

Accept an invitation.

```
qm user accept-user-invite <TOKEN>
```

| Option | Description |
|---|---|
| `TOKEN` | Invite token, from the invitation email |

### approve-user-login

Approve a command line login.

```
qm user approve-user-login [OPTIONS]
```

| Option | Description |
|---|---|
| **`--code-challenge`** | SHA-256 hash of the code verifier, encoded in base64url without padding |
| `--tags` | List of tags given to the token the login creates |

### create-user-token

Create API token.

```
qm user create-user-token [OPTIONS]
```

| Option | Description |
|---|---|
| `--tags` | List of tags associated with the token |
| `--ttl` | Token expiration time in seconds |

### decline-user-invite

Decline an invitation.

```
qm user decline-user-invite <TOKEN>
```

| Option | Description |
|---|---|
| `TOKEN` | Invite token, from the invitation email |

### delete-user-session

Close a session.

```
qm user delete-user-session <SESSION_ID>
```

| Option | Description |
|---|---|
| `SESSION_ID` | Unique ID of the session, as returned by the session list |

### delete-user-token

Delete API token.

```
qm user delete-user-token <TOKEN_ID>
```

| Option | Description |
|---|---|
| `TOKEN_ID` | Unique ID of the token, as returned by the token list |

### get-authenticated-user

Authenticated user.

```
qm user get-authenticated-user
```

### get-invite

Read an invitation by its token.

```
qm user get-invite <TOKEN>
```

| Option | Description |
|---|---|
| `TOKEN` | Invite token, from the invitation email |

### get-user-invites

Invitations addressed to the user.

```
qm user get-user-invites
```

### get-user-org-permissions

Permissions of the authenticated user.

```
qm user get-user-org-permissions <ORG_ID_OR_NAME>
```

| Option | Description |
|---|---|
| `ORG_ID_OR_NAME` | Organization ID or name |

### get-user-orgs

User organizations.

```
qm user get-user-orgs
```

### get-user-sessions

List sessions.

```
qm user get-user-sessions
```

### get-user-tokens

List API tokens.

```
qm user get-user-tokens
```

### update-authenticated-user

Update authenticated user.

```
qm user update-authenticated-user [OPTIONS]
```

| Option | Description |
|---|---|
| `--first-name` | User first name |
| `--last-name` | User last name |
| `--country` | User country as an ISO 3166-1 alpha-2 code |
| `--mobile-phone` | User mobile phone |
| `--mail-mailing-list` | Receive the mailing list |
| `--mail-datasets` | Receive emails about the user's datasets |

## vol-surfaces

### vol-surface-timeseries

Volatility surface.

```
qm vol-surfaces vol-surface-timeseries <ASSET> [OPTIONS]
```

| Option | Description |
|---|---|
| `ASSET` | One of: btc, eth |
| `--start` | Start time for the query |
| `--end` | End time for the query |
| `--limit` | Limit the number of results |
| `--cursor` | Cursor for pagination, use the x-cursor header from the previous response |

## watchlists

### add-item-to-watchlist

Add symbol.

```
qm watchlists add-item-to-watchlist <WATCHLIST_ID> [OPTIONS]
```

| Option | Description |
|---|---|
| `WATCHLIST_ID` |  |
| **`--code`** |  |

### create-watchlist

Create a watchlist.

```
qm watchlists create-watchlist [OPTIONS]
```

| Option | Description |
|---|---|
| **`--name`** |  |
| `--description` |  |

### delete-item-from-watchlist

Remove symbol.

```
qm watchlists delete-item-from-watchlist <WATCHLIST_ID> <CODE>
```

| Option | Description |
|---|---|
| `WATCHLIST_ID` |  |
| `CODE` |  |

### get-watchlist

Get a watchlist.

```
qm watchlists get-watchlist <WATCHLIST_ID>
```

| Option | Description |
|---|---|
| `WATCHLIST_ID` |  |

### get-watchlists

List of watchlists.

```
qm watchlists get-watchlists [OPTIONS]
```

| Option | Description |
|---|---|
| `--name` |  |
| `--search` |  |
| `--cursor` |  |
| `--limit` | Limit the number of results |
