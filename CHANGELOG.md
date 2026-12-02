# Changelog

Todas as mudanças notáveis deste projeto estão documentadas neste arquivo.

O formato segue o padrão [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e o versionamento acompanha a evolução do portfólio.

---

## [3.0.0] - 2026-12-02

Migração completa do portfólio estático para **Django 5.2 + SQLite**, com painel de gerenciamento personalizado, suporte bilíngue, container Docker único com Nginx + Gunicorn e hardening de segurança.

### Adicionado
- **Backend em Django 5.2 + SQLite:** preservação integral da identidade visual dark, partículas animadas em canvas, animações AOS, busca instantânea na Home (`/projects.json`), galeria com lightbox, páginas de detalhe na raiz (`/<slug>/`), Sistema Solar 3D (`/sistemasolar/`) e página `404` personalizada.
- **Painel de Gerência (`/gerencia/`):**
  - Rota administrativa personalizada em `/gerencia/` com tema moderno cinza escuro e azul bebê (`assets/css/admin/custom_admin.css` e `templates/admin/base_site.html`).
  - Gestão completa de **Projetos** (`Project`, seções, galeria de imagens, recursos técnicos, abas extras e histórico de versões), **Páginas Personalizadas** (`CustomPage`) com opção no menu da Home e **Configurações do Site** (`SiteConfig`).
  - Gestão de **Colaboradores / Time** (`TeamMember` + experiências) compartilhada entre a seção *Meu Time* em `/sobremim/` e a aba *Colaboradores* dos projetos com modal de perfil detalhado.
  - Página **Sobre Mim 100% editável** (`AboutProfile`, tags de cabeçalho, informações rápidas, categorias e níveis de habilidades, experiências profissionais e certificados).
- **Recursos opcionais por projeto:** caixa de destaque/contribuição (`mostrar_destaque`) e botão de link externo (`mostrar_link_externo`) configuráveis individualmente por projeto.
- **Suporte bilíngue completo (PT-BR / EN-US):**
  - Seletor flutuante com bandeiras do Brasil e dos EUA (`/idioma/<lang>/`) com persistência em sessão e cookie.
  - Textos estáticos de interface traduzidos (`portfolio/i18n.py`) e campos exclusivos em inglês (`*_en`) em todos os modelos com fallback automático para PT-BR.
- **Versões históricas locais (`/versoes/v1/` e `/versoes/v2/`):**
  - Servidor interno para snapshots estáticos em `legacy_versions/` com reescrita automática de caminhos (`/assets/`, `/images/`, `projects.json`, URLs internas) e iframe interativo na aba *Versões* do projeto Portfólio.
  - Migration de dados `0008_v1_local_legacy_version` migrando automaticamente a versão `v1.0` de `old.tsnunes.com.br` para `/versoes/v1/`.
- **Limpeza automática de mídia (`portfolio/signals.py`):** remoção automática de arquivos antigos ou excluídos na pasta `media/` ao substituir ou apagar registros, verificando antes se outro registro compartilha o mesmo arquivo.
- **Comando de importação idempotente (`import_portfolio`):** importação automatizada de 23 projetos, 89 seções, 58 imagens de galeria, 160 recursos técnicos, abas extras, versões, colaboradores, habilidades, experiências e certificados.
- **Container Docker único (Nginx + Gunicorn + Django + SQLite):**
  - `Dockerfile`, `docker/nginx.conf`, `docker/entrypoint.sh`, `docker-compose.yml` (volumes persistentes `./data`, `./media`, `./legacy_versions`), `.env.example` e publicação automática no GHCR via `.github/workflows/docker-publish.yml`.
- **Suíte de testes automatizados (`portfolio/tests.py`):** 17 testes cobrindo rotas, CRUD dinâmico, bilíngue, limpeza de mídia, versões locais (`/versoes/v1/` e `/versoes/v2/`) e hardening de segurança.

### Segurança
- **Prevenção a XSS na integração com GitHub (`assets/js/pages/project.js`):** escape HTML (`esc()`) em todos os campos retornados pela API pública do GitHub, `encodeURIComponent()` em usuário/repositório e validação da URL do repositório.
- **Rate limiting contra força bruta (`docker/nginx.conf`):** `limit_req_zone` (`5r/m`, `burst=5`) na rota `/gerencia/login/` retornando HTTP `429` em excesso de tentativas.
- **Headers HTTP e proteção de servidor:** `server_tokens off`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `X-Frame-Options: SAMEORIGIN` e `Permissions-Policy`.
- **Execução sem privilégios de `root` (`docker/entrypoint.sh`):** workers do Gunicorn executando com `--user www-data --group www-data` e permissões `0644`/`0755` para uploads.
- **Hardening de cookies, HSTS e rotas internas (`config/settings.py` e `portfolio/views.py`):** `SESSION_COOKIE_HTTPONLY = True`, `SameSite = 'Lax'`, variável `DJANGO_SECURE_SSL` para ativar cookies `Secure` + HSTS em HTTPS, e bloqueio de dotfiles (`.env`, `.git`) e traversal em `/versoes/<pasta>/`.
- **SRI e links externos seguros:** hashes `sha512` verificados em AOS (`2.3.4`) e Font Awesome (`6.4.0`), além de `rel="noopener noreferrer"` nos links `target="_blank"`.

### Alterado
- Rota administrativa alterada de `/admin/` para `/gerencia/`.
- `IMAGE_TAG` padrão definida como `latest` na branch `main` (`e2bd880`).
- Merge da branch `upgrade-for-django` (`55f9ce3`) concluído na `main` (`dbf8f5d`).

---

## [2.1.0] - 2026-12-02

Atualização do portfólio estático v2.0 antes da consolidação com a branch Django (`81c8cb1`).

### Adicionado
- Novos projetos e respectivas galerias/documentações: **MCArchive**, **App Sharkord**, **Leilão API** e **WhatsApp API**.
- Novos certificados e imagens atualizadas (`CertificadoNvidiaIA.jpg`, `cert-protocolos.jpg`, `thalison.jpg`, `LucasCarvalho.png` e novas capturas de projetos).

### Alterado
- Atualização de páginas e scripts estáticos (`index.html`, `projects.json`, `pages/pelicano.html`, `pages/sharkord.html`, `pages/sobremim.html`, `assets/css/pages/project.css`, `assets/css/pages/sobremim.css`, `assets/js/pages/sobremim.js`) e GIFs de demonstração do portfólio.

---

## [2.0.0] - 2026-05-28

Refatoração visual e estrutural completa do portfólio estático (`a2706e8`, `8f71053`).

### Adicionado
- Busca dinâmica na Home alimentada por `projects.json`.
- Páginas dedicadas em `pages/` com abas de documentação, integração com API do GitHub e galeria lightbox.
- Página **Sobre Mim** (`pages/sobremim.html`), **Sistema Solar 3D** (`pages/sistemasolar.html`) e página `404.html`.
- Organização modular de CSS, JS e imagens em `assets/`.

---

## [1.0.0] - 2026-05-28

Lançamento inicial do portfólio pessoal (`c7a3fdb`, `5a6f91f`).

### Adicionado
- Primeira versão pública em HTML, CSS e JavaScript puro com páginas de projetos de infraestrutura, redes e automação.
