from io import StringIO
from os import environ

from flask import Flask, jsonify, request
from flask_cors import cross_origin
from yglu.main import process
from yglu.tree import NodeException

DEFAULT_ORIGINS = ("https://yglu.io", "http://localhost:8888")
DEFAULT_MAX_CONTENT_LENGTH = 256 * 1024


def parse_origins(raw):
    """Parse the comma-separated CORS environment variable."""
    if raw is None or not raw.strip():
        return list(DEFAULT_ORIGINS)
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


def parse_max_content_length(raw):
    try:
        length = int(raw)
    except (TypeError, ValueError):
        return DEFAULT_MAX_CONTENT_LENGTH
    return length if length > 0 else DEFAULT_MAX_CONTENT_LENGTH


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = parse_max_content_length(
    environ.get("MAX_CONTENT_LENGTH"))
origins = parse_origins(environ.get("CORS"))


def mark(line, column):
    return {"line": line, "column": column}


def request_error(message):
    return {"errors": [{"message": message}]}


@app.get("/health")
def health():
    return "ok", 200, {"Content-Type": "text/plain; charset=utf-8"}


@app.route('/yglu/process', methods=['POST'])
@cross_origin(origins=origins)
def process_doc():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(request_error("expected a JSON object body")), 400

    doc = payload.get('doc')
    if not isinstance(doc, str):
        return jsonify(request_error("'doc' is required and must be a string")), 400

    filename = payload.get('filename')
    if filename is not None and not isinstance(filename, str):
        return jsonify(request_error("'filename' must be a string")), 400

    errors = []
    output = StringIO()
    try:
        process(doc, output, filename, errors)
    except Exception as error:  # yglu can fail before collecting the error
        errors.append(error)

    if len(errors) == 0:
        return jsonify({'doc': output.getvalue()})
    return jsonify({'errors': list(build_errors(errors))})


def build_errors(errors):
    for error in errors:
        result = dict()
        lines = str(error).splitlines()
        result['message'] = lines[0] if lines else type(error).__name__
        if isinstance(error, NodeException):
            start = error.start_mark()
            end = error.end_mark()
            result['start'] = mark(start.line, start.column)
            result['end'] = mark(end.line, end.column)
        elif hasattr(error, 'problem_mark'):
            result['message'] = getattr(error, 'problem', None) or result['message']
            problem_mark = error.problem_mark
            position = mark(problem_mark.line, problem_mark.column)
            result['start'] = position
            result['end'] = position
        else:
            result['start'] = mark(0, 0)
            result['end'] = mark(0, 0)
        yield result


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(environ.get('PORT', 3000)))
