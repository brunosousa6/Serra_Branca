from pathlib import Path
from urllib.parse import urlparse
from html import escape
import json
import re
import sys

ROOT = Path(__file__).resolve().parent
if len(sys.argv) != 2:
    raise SystemExit('Uso: python configure_domain.py https://www.seu-site.com.br')
base = sys.argv[1].strip().rstrip('/')
parsed = urlparse(base)
if parsed.scheme != 'https' or not parsed.netloc or parsed.path not in ('', '/'):
    raise SystemExit('Informe a URL HTTPS do dominio definitivo da empresa.')

paths = [
    '/', '/servicos/', '/servicos/fabricacao-instalacao-dutos/',
    '/servicos/climatizacao-comercial-industrial/',
    '/servicos/ventilacao-exaustao/', '/servicos/manutencao/',
    '/projetos/', '/sobre/', '/contato/'
]
for path in paths:
    file_path = ROOT / path.lstrip('/') / 'index.html' if path != '/' else ROOT / 'index.html'
    content = file_path.read_text(encoding='utf-8')
    # Idempotent: clean canonical and og:url regardless of attribute order.
    content = re.sub(r"<link\b(?=[^>]*\brel=['\"]canonical['\"])[^>]*>", '', content, flags=re.I)
    content = re.sub(r"<meta\b(?=[^>]*\bproperty=['\"]og:url['\"])[^>]*>", '', content, flags=re.I)
    full_url = escape(base + path, quote=True)
    # Redes sociais exigem URL absoluta na imagem de compartilhamento.
    content = re.sub(
        r'(<meta property="og:image" content=")[^"]*(")',
        lambda m: m.group(1) + escape(base, quote=True) + '/assets/img/og-serra-branca.jpg' + m.group(2), content
    )
    content = content.replace(
        '</head>',
        f'<link rel="canonical" href="{full_url}"><meta property="og:url" content="{full_url}"></head>'
    )
    if path == '/':
        def update_schema(match):
            schema = json.loads(match.group(2))
            if schema.get('@type') != 'HVACBusiness':
                return match.group(0)
            schema['url'] = base + '/'
            schema['image'] = base + '/assets/img/hvac-industrial-hero.webp'
            schema['logo'] = base + '/assets/img/logo-serra-branca.webp'
            return match.group(1) + json.dumps(schema, ensure_ascii=False) + match.group(3)
        content = re.sub(
            r'(<script[^>]*type="application/ld\+json"[^>]*>)(.*?)(</script>)',
            update_schema, content, flags=re.S
        )
    file_path.write_text(content, encoding='utf-8')

(ROOT / 'sitemap.xml').write_text(
    (ROOT / 'sitemap.template.xml').read_text(encoding='utf-8').replace('{{SITE_URL}}', base),
    encoding='utf-8'
)
(ROOT / 'robots.txt').write_text(
    f'User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n', encoding='utf-8'
)
print('Dominio configurado:', base)
