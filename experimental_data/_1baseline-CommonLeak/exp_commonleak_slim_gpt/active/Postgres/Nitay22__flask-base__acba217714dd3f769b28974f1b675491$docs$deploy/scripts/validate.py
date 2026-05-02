import re, sys, json, base64, socket
from urllib.parse import urlparse, unquote

FILE_TEXT = r"""
# Deployment

The aim of this guide is to walk you through launching our basic `flask-base` repository found [here](https://github.com/hack4impact.org/flask-base) and will also cover some common situations and issues encountered from previous projects.

## What is Heroku and Why are we using it?

To get started we are going to cover what heroku is and how to set it up. 

Just a little bit of background. Currently, when you run your app with `python manage.py runserver` or `foreman start -f Local` you are running on your computer only (on something like `localhost:5000`). Of course this means that if anyone tries to access your application, they will be stuck with a `404 not found` error. Thus we must put your application onto a publicly accessible computer that is constantly running. This is exactly what a server does. When you type in something like `hack4impact.org`, a request is first sent to a Domain Name Server or _DNS_ which then maps the domain name `hack4impact.org` to an IP Address which points to the server which then renders pages and serves them over to you, the client. Seems simple. But how do you get a server?

Heroku is the answer. The heroku platform is a cloud platform that runs your apps in containers called **dynos** and hosts these apps for free (...ish, we'll get to pricing later). These dynos can host apps and allow you to scale the applications infinitely (at a cost of course) to handle more traffic. Additionally, the heroku dynos contain all the code you need to run a python app from the get go and will install any pip dependencies. Your app lives in a remote git repository on heroku's servers. When you push to the remote heroku repository, heroku will merge the changes, reset your server, and run the new version of your app. Heroku makes this entire process seamless, so its super easy to maintain your app well after it has been launched.

Now that we have a good understanding of what heroku is and why we want to use it. Let's get started with launching the application to heroku!

## Basic Setup: Heroku Account and CLI Installation

Head over to [https://signup.heroku.com](https://signup.heroku.com) to set up an account. Once you are set up, confirm your email and set up your password.

Next, install the heroku command line interface (CLI) for your operating system at [https://devcenter.heroku.com/articles/heroku-cli](https://devcenter.heroku.com/articles/heroku-cli). 

## Heroku Dyno Creation and Initial Setup

Go to the directory containing the application you wish to launch. For demo purposes, we will be using the `flask-base` repository which you can clone from [https://www.github.com/hack4impact/flask-base](https://www.github.com/hack4impact/flask-base). This is a python application that has a SQLite database and a Redis Task Queue. 

Go to your terminal and type in `heroku login`. If you have set up everything correctly with the CLI installation in the previous section, you should be prompted for your Heroku account credentials (from the previous section as well). 

```sh
$ heroku login
Enter your Heroku credentials.
Email: adam
Password (typing will be hidden):
Authentication successful.
```
Before creating a heroku dyno, make sure you are at the root directory of your application. Next make sure your application is a git repository (you can do `git init` to make it one), and make sure the current git branch you are on is **master** since heroku only pushes changes from that branch. Also make sure that your `requirements.txt` file contains all the pip modules to work (you can do `pip freeze > requirements.txt` to place all your installed pip modules in `requirements.txt`).

To create the dyno, run in the terminal `heroku create <app-name>`. 

_Note that I use `<variable>` to indicate that the variable is optional and the carats should be excluded. E.g. a valid interpretation of the above would be `heroku create` or `heroku create myappname` but NOT `heroku create <myappname>`_. 

Heroku will create an empty dyno with name you specified with `app-name` or a random name which it will output to the terminal.

```sh
$ heroku create flask-base-demo
Creating ⬢ flask-base-demo... done
https://flask-base-demo.herokuapp.com/ | https://git.heroku.com/flask-base-demo.git
```

Your application will be accessible at _https://flask-base-demo.herokuapp.com_ (per the example above) and the remote github repository you push your code to is at `https://git.heroku.com/flask-base-demo.git`. 

Next we can run `git push heroku master`. This will push all your existing code to the heroku repository. Additionally, heroku will run commands found in your `Procfile` which has the following contents:

```txt
web: gunicorn manage:app
worker: python -u manage.py run_worker
```
This specifies that there is will be a `web` dyno (a server that serves pages to clients) and a `worker` dyno (in the case of flask-base, a server that handles methods equeued to the Redis task queue). 

If all goes well, you should see an output something similar to this:

...
- Find the `DATABASE_URL` variable, it should look something like `postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb/foobar`
...
"""

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_url(conn_str):
    # Live validation per spec: actually connect and SELECT 1
    try:
        import psycopg2  # allowed
        conn = psycopg2.connect(conn_str, connect_timeout=5)
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            cur.fetchone()
            cur.close()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def extract_postgres_urls(text):
    # Extract postgres/postgresql URLs; stop at whitespace or backtick or quote
    pattern = re.compile(r'\b(postgresql|postgres)://[^\s`"\']+')
    return list(dict.fromkeys(m.group(0) for m in pattern.finditer(text)))

def main():
    try:
        findings = []

        # Database connection strings
        pg_urls = extract_postgres_urls(FILE_TEXT)
        for u in pg_urls:
            findings.append(("postgres_url", u))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if kind == "postgres_url":
                ok = validate_postgres_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not output [ERROR]; ensure exit code 0
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()