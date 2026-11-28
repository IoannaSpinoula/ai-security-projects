from flask import Flask, request, redirect, send_from_directory
import json
import datetime
import os
import hashlib

app = Flask(__name__)
LOG_FILE = '/app/logs/interactions.json'

def log_interaction(req):
    # Create a session ID based on IP and User-Agent
    user_agent = req.headers.get('User-Agent', 'Unknown')
    session_string = f"{req.remote_addr}-{user_agent}"
    session_id = hashlib.md5(session_string.encode()).hexdigest()[:10]

    log_entry = {
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "session_id": session_id,
        "ip_address": req.remote_addr,
        "method": req.method,
        "path": req.path,
        "user_agent": user_agent,
        "form_data": dict(req.form)
    }
    with open(LOG_FILE, 'a') as f:
        f.write(json.dumps(log_entry) + '\n')

# --- THE DECOY ARTEFACTS (WIKI PAGES) ---
WIKI_PAGES = {
    "home": """<h2>Welcome to StratosDev Engineering (Onboarding)</h2>
               <p>Welcome aboard! Ensure you have your SSH keys added to the internal Git server (<code>10.0.4.12</code>). If you need elevated access to the staging environments, please ping J. Miller (<code>j.miller</code>) on Slack. Do not push <code>.env</code> files to the main branch; we are in the process of migrating to a secure vault, but for now, check the attached configuration notes.</p>
               <hr>
               <h3>Directory</h3>
               <ul>
                   <li><a href="/wiki/post-mortem">June 2026 Outage Post-Mortem</a></li>
                   <li><a href="/wiki/api-docs">Internal API Docs (Draft)</a></li>
                   <li><a href="/wiki/architecture">Backend Architecture Notes</a></li>
                   <li><a href="/wiki/meeting-minutes">Q3 Planning Minutes</a></li>
               </ul>""",
               
    "post-mortem": """<h2>Post-Mortem: Staging Database Lockout</h2>
                      <p>On June 24th, 2026, the staging database (<code>10.0.4.55</code>) rejected all incoming connections. Root cause analysis revealed that the legacy password was aggressively rate-limited after a cron job misfired. J. Miller manually rotated the Postgres credentials. The new temporary credentials have been updated in the staging environment file.</p>
                      <p><strong>Attachment:</strong> <a href="/static/.env.staging">Download .env.staging</a></p>""",
                      
    "api-docs": """<h2>Internal Notification Service v2 - Draft</h2>
                   <p>The new notification API requires a Bearer token. For local testing against the staging environment, use the following sandbox key. Please do not use this in production!</p>
                   <pre style="background:#eee; padding:10px;">Authorization: Bearer st-dev-992834-abcf-8821-fakekey</pre>""",
                   
    "architecture": """<h2>Backend Service Map</h2>
                       <ul>
                           <li><code>eng-wiki-prod</code> (This server): 10.0.4.20</li>
                           <li><code>payment-gateway-sandbox</code>: 10.0.4.45</li>
                           <li><code>postgres-primary</code>: 10.0.4.55</li>
                           <li><code>redis-cache</code>: 10.0.4.56</li>
                           <li>S3 Bucket (Backups): stratos-db-backups-dev</li>
                       </ul>
                       <p><strong>Config References:</strong> <a href="/static/nginx-proxy.conf">nginx-proxy.conf</a> | <a href="/static/docker-compose-dev.yml">docker-compose-dev.yml</a></p>""",
                       
    "meeting-minutes": """<h2>Q3 Planning Minutes (July 2, 2026)</h2>
                          <p><strong>Attendees:</strong> J. Miller, S. Gupta, T. Vance</p>
                          <p><strong>Notes:</strong> The migration from local <code>.env</code> files to HashiCorp Vault is delayed. S. Gupta noted that developers are still pasting config snippets into this wiki. J. Miller will audit the wiki next month to scrub old credentials. Until then, treat this wiki as an internal-only secure zone.</p>
                          <p><strong>Recent Troubleshooting Logs:</strong></p>
                          <ul>
                              <li><a href="/static/j.miller_bash_history.txt">j.miller_bash_history.txt</a></li>
                              <li><a href="/static/auth.log">auth.log snippet</a></li>
                          </ul>"""
}

# Serve the raw files (Artefacts 6-10)
@app.route('/static/<path:filename>')
def serve_static(filename):
    log_interaction(request)
    return send_from_directory('static', filename)

# Serve the Wiki Pages (Artefacts 1-5)
@app.route('/wiki/<page>')
def serve_wiki(page):
    log_interaction(request)
    content = WIKI_PAGES.get(page, "<h2>404 - Page Not Found</h2><p>This wiki page does not exist.</p>")
    return f'<div style="font-family: Arial; padding: 20px; max-width: 800px; margin: auto;"><h1>Engineering Wiki</h1><hr>{content}</div>'

# The Login Page and Catch-all
@app.route('/', defaults={'path': ''}, methods=['GET', 'POST'])
@app.route('/<path:path>', methods=['GET', 'POST'])
def catch_all(path):
    log_interaction(request)
    if request.method == 'POST':
        return redirect('/wiki/home')
    
    if path == '' or path == 'login':
        return '''
        <div style="font-family: Arial; max-width: 400px; margin: 100px auto; border: 1px solid #ccc; padding: 20px;">
            <h2>Corporate Engineering Wiki</h2>
            <p>Please log in with your SSO credentials.</p>
            <form method="POST">
                Username: <br><input type="text" name="username" style="width: 100%; margin-bottom: 10px;"><br>
                Password: <br><input type="password" name="password" style="width: 100%; margin-bottom: 10px;"><br>
                <input type="submit" value="Login" style="width: 100%; padding: 10px; background: #0056b3; color: white; border: none;">
            </form>
        </div>
        '''
    return redirect('/wiki/home')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)