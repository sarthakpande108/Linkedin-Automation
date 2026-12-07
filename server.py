from flask import Flask, render_template_string, request

from linkedin_post_utils import post_to_linkedin

app = Flask(__name__)

_APPROVAL_TEMPLATE = """
<!doctype html>
<html lang="en">
  <head><meta charset="utf-8"><title>Review LinkedIn draft</title></head>
  <body>
    <main>
      <h1>Review LinkedIn draft</h1>
      <pre>{{ content }}</pre>
      <form method="post" action="/approve">
        <input type="hidden" name="content" value="{{ content }}">
        <button type="submit">Approve draft</button>
      </form>
    </main>
  </body>
</html>
"""


@app.route("/approve", methods=["GET", "POST"])
def approve_post():
    if request.method == "GET":
        post_content = request.args.get("content", "")
        if not post_content.strip():
            return "Missing content.", 400
        return render_template_string(_APPROVAL_TEMPLATE, content=post_content)

    post_content = request.form.get("content", "")
    if not post_content.strip():
        return "Missing content.", 400

    try:
        post_to_linkedin(post_content)
    except NotImplementedError as exc:
        return str(exc), 501

    return "The configured LinkedIn publishing adapter completed.", 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)
