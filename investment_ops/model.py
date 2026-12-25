"""Optional Azure OpenAI summary of synthetic evidence. Never makes a workflow decision."""
import os, json
from urllib.parse import urlparse
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def summarize(state):
    try:
        from azure.identity import DefaultAzureCredential, ManagedIdentityCredential
    except ImportError:
        raise RuntimeError("Install the azure extra: pip install -e '.[azure]'") from None
    u = urlparse(os.environ["AZURE_OPENAI_ENDPOINT"])
    if (u.scheme != "https" or not u.hostname or not u.hostname.endswith(".openai.azure.com") or
        u.username or u.password or u.port is not None or u.path not in ("", "/") or u.query or u.fragment):
        raise ValueError("Expected HTTPS public-Azure OpenAI resource endpoint")
    if os.getenv("AZURE_AUTH_MODE") == "managed_identity":
        cid = os.getenv("AZURE_CLIENT_ID")
        cred = ManagedIdentityCredential(client_id=cid) if cid else ManagedIdentityCredential()
    else:
        cred = DefaultAzureCredential(exclude_interactive_browser_credential=True)
    token = cred.get_token("https://cognitiveservices.azure.com/.default").token
    body = {"model": os.environ["AZURE_OPENAI_DEPLOYMENT"], "max_completion_tokens": 300, "messages": [
        {"role":"system", "content":"Summarize the supplied fictional evidence in two sentences. "
         "Do not decide, authorize, recommend trades, or add facts. The workflow policy decision is authoritative."},
        {"role":"user","content":json.dumps({"evidence":state["evidence"],"status":state["status"]})}
    ]}
    req = Request("https://" + u.hostname + "/openai/v1/chat/completions",
        json.dumps(body).encode(), {"Authorization":"Bearer " + token,"Content-Type":"application/json"}, method="POST")
    try:
        with build_opener(NoRedirect).open(req, timeout=20) as result:
            content=json.load(result)["choices"][0]["message"]["content"]
    except HTTPError as exc:
        raise RuntimeError(f"Azure model returned HTTP {exc.code}") from None
    except (URLError, TimeoutError, KeyError, IndexError, TypeError, ValueError):
        raise RuntimeError("Azure summary unavailable") from None
    if not isinstance(content,str):
        raise RuntimeError("Azure summary unavailable")
    return content[:1500]
