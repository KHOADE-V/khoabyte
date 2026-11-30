import socket
import httpx
import dns.resolver
from app.services.validators import validate_domain, validate_ip, validate_github_name

HEADERS = {"User-Agent": "KHOABYTE-OSINT/1.0 (public-data-research)"}

async def domain_lookup(raw_domain: str):
    domain = validate_domain(raw_domain)
    result = {"target": domain, "sources": [], "dns": {}, "rdap": None, "certificates": None}
    try:
        answers = dns.resolver.resolve(domain, "A", lifetime=5)
        result["dns"]["A"] = sorted({r.to_text() for r in answers})
    except Exception as exc:
        result["dns"]["A_error"] = str(exc)
    for record in ("AAAA", "MX", "NS", "TXT"):
        try:
            answers = dns.resolver.resolve(domain, record, lifetime=5)
            result["dns"][record] = [r.to_text() for r in answers]
        except Exception:
            result["dns"][record] = []
    async with httpx.AsyncClient(timeout=12, headers=HEADERS, follow_redirects=False) as client:
        try:
            response = await client.get(f"https://rdap.org/domain/{domain}")
            if response.status_code == 200:
                result["rdap"] = response.json()
                result["sources"].append("https://rdap.org/")
            else:
                result["rdap"] = {"status_code": response.status_code}
        except httpx.HTTPError as exc:
            result["rdap"] = {"error": str(exc)}
        try:
            response = await client.get("https://crt.sh/", params={"q": f"%.{domain}", "output": "json"})
            if response.status_code == 200:
                rows = response.json()
                result["certificates"] = rows[:50] if isinstance(rows, list) else []
                result["sources"].append("https://crt.sh/")
        except (httpx.HTTPError, ValueError):
            result["certificates"] = []
    return result

async def ip_lookup(raw_ip: str):
    ip = validate_ip(raw_ip)
    async with httpx.AsyncClient(timeout=12, headers=HEADERS) as client:
        response = await client.get(f"https://rdap.org/ip/{ip}")
        response.raise_for_status()
        data = response.json()
    return {
        "target": ip,
        "name": data.get("name"),
        "handle": data.get("handle"),
        "startAddress": data.get("startAddress"),
        "endAddress": data.get("endAddress"),
        "country": data.get("country"),
        "type": data.get("type"),
        "entities": [
            {"handle": e.get("handle"), "roles": e.get("roles", [])}
            for e in data.get("entities", [])[:20]
        ],
        "source": "https://rdap.org/"
    }

async def github_lookup(raw_name: str):
    name = validate_github_name(raw_name)
    async with httpx.AsyncClient(timeout=12, headers=HEADERS) as client:
        response = await client.get(f"https://api.github.com/users/{name}")
        response.raise_for_status()
        user = response.json()
        repos_response = await client.get(
            f"https://api.github.com/users/{name}/repos",
            params={"per_page": 30, "sort": "updated"}
        )
        repos_response.raise_for_status()
        repos = repos_response.json()
    return {
        "user": {
            "login": user.get("login"), "name": user.get("name"),
            "bio": user.get("bio"), "company": user.get("company"),
            "location": user.get("location"), "blog": user.get("blog"),
            "public_repos": user.get("public_repos"),
            "followers": user.get("followers"), "following": user.get("following"),
            "created_at": user.get("created_at"), "html_url": user.get("html_url")
        },
        "repositories": [{
            "name": r.get("name"), "description": r.get("description"),
            "language": r.get("language"), "stars": r.get("stargazers_count"),
            "forks": r.get("forks_count"), "updated_at": r.get("updated_at"),
            "url": r.get("html_url"), "visibility": r.get("visibility")
        } for r in repos],
        "source": "https://api.github.com/"
    }
