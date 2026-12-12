# Serra Branca Ar Condicionado — Site institucional (versão HVAC)

**Projeto pronto para hospedar como site estático** com 8 páginas, layout responsivo e SEO inicial.

## Conteúdo entregue

- Marca modernizada: `assets/img/logo-serra-branca.webp` (otimizada para site) e `materiais-originais-gerados/logo-serra-branca.png` (PNG em alta resolução). A pasta de originais tambem contem `logo-serra-branca-opcao-inicial.png` como alternativa de design; a logo final refinada e a aplicada no site.
- 3 fotografias **ilustrativas geradas digitalmente**: galpão com HVAC, equipe de instalação e sistemas de ventilação/exaustão.
- 9 fotografias **do portfólio da Serra Branca** preservadas do pacote original.
- Imagens web otimizadas em `.webp` e originais gerados em `.png` para outras peças.
- Identidade aplicada ao cabeçalho/rodapé em todas as páginas; hero e páginas de serviços atualizados.
- Página de ar-condicionado industrial e HVAC focada em buscas relevantes de Curitiba.
- Botões de orçamento com WhatsApp e galeria com fotos reais.

**IMPORTANTE:** as imagens geradas por IA são apenas ilustrativas e foram identificadas como tal nas páginas. Não as apresente como obras executadas pela Serra Branca. As 9 imagens `.webp` originais pertencem ao portfólio apresentado pelo usuário (extraídas de um PDF; qualidade limitada); substitua por fotos originais de alta resolução quando disponíveis.

## Visualizar localmente

Abra um terminal dentro desta pasta e execute:

```bash
py -m http.server 8000
```

Se `py` não estiver disponível, use `python -m http.server 8000`. Para encerrar, pressione `Ctrl+C`.

Acesse `http://localhost:8000`. Não basta abrir `index.html` diretamente em todas as hospedagens: o site usa caminhos absolutos `/assets/...`.

## Publicar

Envie o **conteúdo desta pasta** para Cloudflare Pages (upload direto ou GitHub), Netlify ou serviço de hospedagem estática. Build: nenhum. Pasta de saída: raiz `/`. O diretório `materiais-originais-gerados/` é de apoio e pode ser excluído do upload de produção (mas está no pacote para uso posterior).

### Cloudflare Pages via GitHub

1. Em **Workers & Pages**, crie um projeto Pages conectado ao repositório `brunosousa6/Serra_Branca`.
2. Branch de produção: `main`. Framework preset: nenhum.
3. Build command: vazio. Build output directory: `/`.
4. Publique na raiz do domínio: os caminhos `/assets/...` não funcionam em subpasta (por exemplo, GitHub Pages em `/Serra_Branca/`).

Antes de publicar com domínio próprio, execute:

```bash
python configure_domain.py https://www.SEU-DOMINIO.com.br
```

Isso ajusta URLs canônicas, sitemap e robots.txt conforme o domínio real.

## Checklist antes da divulgação

1. **Confirmar telefone e WhatsApp** com Diego: (11) 94855-3404, conforme portfólio (DDD 11 apesar da sede em Curitiba).
2. **Confirmar e-mail**: diego.serrabrancaar@gmail.com, conforme portfólio.
3. **Confirmar endereço oficial**: PDF lista duas ruas/CEPs; site mostra Curitiba/PR por enquanto.
4. Registrar domínio, publicar e ativar HTTPS.
5. Validar empresa e área de atendimento no Perfil da Empresa no Google.
6. Adicionar domínio no Google Search Console e enviar `/sitemap.xml`.
7. Solicitar e publicar avaliações **reais**, sem inventar depoimentos ou números.
8. Substituir fotografias extraídas do PDF por originais quando puder.
9. Testar desempenho no Lighthouse e conferir em celulares.

O site está otimizado inicialmente para mecanismos de busca, mas **não há garantia de indexação nem de posição no Google**. Os contatos foram transcritos do portfólio, não confirmados independentemente.
