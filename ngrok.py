from pyngrok import ngrok

def start_ngrok():
    url = ngrok.connect(5000).public_url
    print(f"Ngrok Tunnel URL: {url}")
    return url

"""
This script uses ngrok to create a secure public URL for a local web server. 
When you run a web app (e.g., Flask) on your computer at port 5000, it's normally 
only accessible on your machine. The `start_ngrok` function opens a tunnel 
using ngrok and prints a sharable URL, so others (or cloud services like 
webhooks, APIs, etc.) can access your app remotely over the internet.
"""
