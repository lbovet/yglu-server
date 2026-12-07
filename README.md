# yglu-server

[Yglu](https://yglu.io) ᕄ !? — YAML glue for structural templating and
processing — as a service.

The server exposes Yglu's processing engine over HTTP. It is the background
endpoint used by the [yglu.io](https://yglu.io) playground.

- Runtime: Python 3.12, Flask + gunicorn
- Deploy: [dokku/github-action](https://github.com/dokku/github-action), app
  `yglu-server` on `cloudbox`
- Domain: <https://yglu.chee.li>

## API

**`POST`** `/yglu/process`

Request:

```json
{
    "doc": "a: !? 1 + 1",
    "filename": "input.yml"
}
```

- `doc`: The YAML input. **Required**.
- `filename`: A filename to use in the error report. Optional.

Response:

```json
{
    "doc": "a: 2"
}
```

- `doc`: The YAML output.

```json
{
    "errors": [
        {
            "message": "unexpected end of input...",
            "start": {
                "line": 2,
                "column": 3
            },
            "end": {
                "line": 2,
                "column": 4
            }
        }
    ]
}
```

- `errors`: List of processing errors.

A malformed body (not a JSON object, or a missing/non-string `doc`) answers
`400` with the same `errors` envelope.

**`GET`** `/health` answers `ok`. There is no landing page: only the endpoint is
exposed.

## Configuration

| Variable             | Default                                      | Meaning                          |
| -------------------- | -------------------------------------------- | -------------------------------- |
| `PORT`               | `3000`                                       | Port gunicorn binds to           |
| `CORS`               | `https://yglu.io,http://localhost:8888`      | Comma-separated allowed origins  |
| `MAX_CONTENT_LENGTH` | `262144`                                     | Request body limit, in bytes     |

## Local development

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/flask --app server run --port 3000
```

Or with the production server:

```bash
.venv/bin/gunicorn --bind 0.0.0.0:3000 server:app
```

## Deployment

Any push to `main` triggers the "Deploy to Dokku" workflow, which creates the
`yglu-server` Dokku app if needed, sets the `yglu.chee.li` alias and port
mappings, attaches the `cloudbox` network and enables Let's Encrypt. The
`DOKKU_DEPLOY_KEY` repository secret is required.
