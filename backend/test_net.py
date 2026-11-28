from sandbox import run_python
code = "import urllib.request\nurllib.request.urlopen('http://example.com', timeout=5)"
print(run_python(code))
