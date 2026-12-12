# Connecting real sources to the register of acts

`contradish act serve` is a small HTTP service, standard library only, that records changes from the places
people actually make them into the register of acts (docs/CORE.md). It also serves the resulting state to agents.

Every request is checked against its platform's signature before anything is recorded. A verified request is
recorded whether or not it takes effect, and the person who sent it is told which. A request whose signature does
not verify is refused and recorded nowhere.

## Set it up

1. Make an operator key and start the register. Keep the key off any machine the agent runs on.

   ```bash
   contradish act keygen operator.key
   contradish act register init acts/ constitution.json --key operator.key
   ```

   `contradish/templates/act_constitution_example.json` is a starting constitution. It defines the rules, their
   owners and procedures, and which channels attest their senders.

2. Write a sources file. `contradish/templates/act_sources_example.json` is a template. It maps Slack user ids to the
   people the constitution names, and Slack channel ids to its channels. It never contains a secret, only the name
   of the environment variable that holds one.

3. Set the secrets in the service's environment, never in a file or a chat:

   ```bash
   export SLACK_SIGNING_SECRET=...      # from your Slack app's Basic Information page
   export ADMIN_PANEL_SECRET=...        # any long random string, shared with the system that posts webhooks
   ```

4. Run it behind HTTPS (a reverse proxy, or your platform's ingress):

   ```bash
   contradish act serve acts/ --key operator.key --sources sources.json --host 0.0.0.0 --port 8787
   ```

## Slack

Create a Slack app with a slash command, say `/policy`, whose request URL is `https://YOUR-HOST/slack`. People then
type:

```
/policy set returns_days 45
/policy set fee_waiver_days 11 until 2026-03-31
/policy set discount_cap 20 from 2027-01-01
```

Slack signs each request and names the user, so the channel attests the sender. The reply, visible only to the
person who typed it, says whether the change took effect, and if not, why. For example:

- someone who does not own the rule;
- the right person in a channel that is not the rule's procedure;
- one of two joint owners, waiting for the other.

## Webhooks

Any system can post a change to `https://YOUR-HOST/hook/NAME`, where NAME is the webhook's name in the sources file,
by signing the body with the shared secret:

```
X-Contradish-Timestamp: <unix seconds>
X-Contradish-Signature: <hex HMAC-SHA256 of "<timestamp>.<body>">

{"id": "chg-1042", "sender": "Head of Billing", "rule": "fee_waiver_days", "value": 7}
```

`contradish.act_ingest.sign_webhook(secret, body)` produces the headers. A webhook's `sender` is attested by the
system that holds the secret, so give a webhook only to a system that authenticates its own users.

## Agents

An agent reads the state; it never writes it:

- `GET /state` returns JSON: the state, the unsettled rules, the register's head and the brief.
- `GET /brief` returns the brief as text, ready for a system prompt.
- `contradish mcp --acts acts/` serves the same state as the MCP tool `governed_state`.
- `ActGuard(register="acts/").wrap(chat)` puts the brief in front of any chat function.

## Guarantees and limits

- **Replays.** Requests older than five minutes are refused. A request Slack retries is recorded once, keyed by its
  trigger id; a webhook is keyed by its id.
- **One writer.** Writes to a register are serialized in one process. Run one `serve` per register.
- **Verification.** `contradish act register verify acts/ --head HEAD` checks the register. Publish the head
  somewhere else, such as the certificate log, so truncation is caught.
- **Identities.** The mapping from Slack user to person is the operator's. A wrong mapping records wrong acts, and
  the register shows who was mapped to whom in every entry's `source` field.
