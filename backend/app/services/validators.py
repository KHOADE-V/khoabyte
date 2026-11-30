import ipaddress
import re

DOMAIN_RE = re.compile(r"^(?=.{1,253}$)(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,63}$")
GITHUB_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")

def validate_domain(value: str) -> str:
    value = value.strip().rstrip(".")
    if not DOMAIN_RE.fullmatch(value):
        raise ValueError("Informe um domínio válido, como example.com.")
    return value.lower()

def validate_ip(value: str) -> str:
    ip = ipaddress.ip_address(value.strip())
    if not ip.is_global:
        raise ValueError("Por segurança, somente endereços IP públicos são aceitos.")
    return str(ip)

def validate_github_name(value: str) -> str:
    value = value.strip()
    if not GITHUB_RE.fullmatch(value):
        raise ValueError("Nome de usuário GitHub inválido.")
    return value
