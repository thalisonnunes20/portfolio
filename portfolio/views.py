import mimetypes
import re
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.clickjacking import xframe_options_sameorigin

from .i18n import SUPPORTED_LANGUAGES, get_current_lang
from .models import (
    AboutExperience,
    AboutProfile,
    Certificate,
    CustomPage,
    Project,
    SiteConfig,
    SkillCategory,
    TeamMember,
)

REWRITABLE_TEXT_SUFFIXES = frozenset({'.html', '.htm', '.json', '.js'})


def _localize_site_config(site_config: SiteConfig, lang: str) -> dict:
    """Resolve os campos de SiteConfig no idioma ativo com fallback para PT-BR."""
    return {
        'titulo_site': site_config.tr('titulo_site', lang),
        'nome': site_config.nome,
        'subtitulo_hero': site_config.tr('subtitulo_hero', lang),
        'github_url': site_config.github_url,
        'linkedin_url': site_config.linkedin_url,
        'email': site_config.email,
        'projetos_intro': site_config.tr('projetos_intro', lang),
        'sobre_resumo': site_config.tr('sobre_resumo', lang),
        'contato_texto': site_config.tr('contato_texto', lang),
        'footer_texto': site_config.tr('footer_texto', lang),
        'footer_subtexto': site_config.tr('footer_subtexto', lang),
        'mostrar_popup_teste': site_config.mostrar_popup_teste,
        'popup_titulo': site_config.tr('popup_titulo', lang),
        'popup_mensagem': site_config.tr('popup_mensagem', lang),
        'popup_url': site_config.popup_url,
        'popup_url_label': site_config.popup_url_label,
    }


def _determine_default_tab(
    has_github: bool,
    has_colaboradores: bool,
    has_gallery: bool,
    has_resources: bool,
    extra_tabs: list,
    has_versions: bool,
) -> str:
    """Seleciona a primeira aba disponível como aba ativa inicial."""
    if has_github:
        return 'github'
    if has_colaboradores:
        return 'colaboradores'
    if has_gallery:
        return 'galeria'
    if has_resources:
        return 'recursos'
    if extra_tabs:
        return extra_tabs[0]['slug_aba']
    if has_versions:
        return 'versoes'
    return ''


def set_language(request, lang: str):
    """Salva a preferência de idioma (pt/en) na sessão e cookie e redireciona de volta."""
    chosen = lang if lang in SUPPORTED_LANGUAGES else 'pt'
    request.session['site_lang'] = chosen

    next_url = request.GET.get('next') or request.META.get('HTTP_REFERER') or '/'
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        next_url = '/'

    response = redirect(next_url)
    response.set_cookie(
        'site_lang',
        chosen,
        max_age=365 * 24 * 60 * 60,
        httponly=True,
        secure=request.is_secure() or settings.SESSION_COOKIE_SECURE,
        samesite='Lax',
    )
    return response


def home(request):
    """Renderiza a página inicial com busca e grid carregado dinamicamente via /projects.json."""
    lang = get_current_lang(request)
    site_config = _localize_site_config(SiteConfig.get_solo(), lang)
    menu_pages = [
        {
            'titulo': page.tr('titulo', lang),
            'url': page.get_absolute_url(),
        }
        for page in CustomPage.objects.filter(publicada=True, mostrar_no_menu=True)
    ]
    return render(
        request,
        'portfolio/home.html',
        {
            'site_config': site_config,
            'menu_pages': menu_pages,
        },
    )


def projects_json(request):
    """Retorna os projetos publicados em JSON no idioma ativo."""
    lang = get_current_lang(request)
    projects = Project.objects.filter(publicado=True, destaque_home=True)
    payload = [
        {
            'nome': project.tr('nome', lang),
            'descricao': project.tr('descricao_card', lang),
            'tags': project.get_tags_card_list(lang),
            'imagem': project.imagem.url if project.imagem else '',
            'url': project.get_absolute_url(),
            'alt': project.imagem_alt or project.tr('nome', lang),
        }
        for project in projects
    ]
    response = JsonResponse(payload, safe=False)
    response['Cache-Control'] = 'no-store'
    return response


def sobremim(request):
    """Renderiza a página Sobre Mim 100% editável pelo SQLite no idioma ativo."""
    lang = get_current_lang(request)
    site_config = _localize_site_config(SiteConfig.get_solo(), lang)

    profile = (
        AboutProfile.objects.prefetch_related('header_tags', 'info_items').first()
        or AboutProfile.get_solo()
    )
    about = {
        'titulo': profile.tr('titulo', lang),
        'subtitulo': profile.tr('subtitulo', lang),
        'foto': profile.foto,
        'bio_paragraphs': profile.get_bio_paragraphs(lang),
    }
    header_tags = [
        {'texto': tag.tr('texto', lang), 'icone': tag.icone}
        for tag in profile.header_tags.all()
    ]
    info_items = [
        {
            'rotulo': item.tr('rotulo', lang),
            'valor': item.tr('valor', lang),
            'icone': item.icone,
        }
        for item in profile.info_items.all()
    ]

    skill_categories = [
        {
            'nome': cat.tr('nome', lang),
            'icone': cat.icone,
            'skills': [
                {'nome': sk.tr('nome', lang), 'nivel': sk.nivel}
                for sk in cat.skills.all()
            ],
        }
        for cat in SkillCategory.objects.prefetch_related('skills').filter(ativo=True)
    ]

    experiences = [
        {
            'cargo': exp.tr('cargo', lang),
            'empresa': exp.empresa,
            'periodo': exp.tr('periodo', lang),
            'descricao': exp.tr('descricao', lang),
            'tags': exp.get_tags_list(lang),
        }
        for exp in AboutExperience.objects.filter(ativo=True)
    ]

    certificates = [
        {
            'titulo': cert.tr('titulo', lang),
            'tipo': cert.tr('tipo', lang),
            'instituicao': cert.instituicao,
            'ano': cert.ano,
            'icone': cert.icone,
            'instituicao_icone': cert.instituicao_icone,
            'imagem': cert.imagem,
            'legenda': cert.tr('legenda', lang) or f'{cert.tr("titulo", lang)} · {cert.instituicao} · {cert.ano}',
        }
        for cert in Certificate.objects.filter(ativo=True)
    ]

    members_qs = list(
        TeamMember.objects.prefetch_related('experiencias').filter(
            ativo=True,
            mostrar_em_sobremim=True,
        )
    )
    team_members = [
        {
            'pk': m.pk,
            'nome': m.nome,
            'cargo': m.tr('cargo', lang),
            'foto': m.foto,
            'descricao_curta': m.tr('descricao_curta', lang),
            'github_url': m.github_url,
            'linkedin_url': m.linkedin_url,
            'portfolio_url': m.portfolio_url,
        }
        for m in members_qs
    ]
    team_members_data = [member.to_modal_dict(lang) for member in members_qs]
    return render(
        request,
        'portfolio/sobremim.html',
        {
            'site_config': site_config,
            'about': about,
            'header_tags': header_tags,
            'info_items': info_items,
            'skill_categories': skill_categories,
            'experiences': experiences,
            'certificates': certificates,
            'team_members': team_members,
            'team_members_data': team_members_data,
        },
    )


def sistemasolar(request):
    """Renderiza a página interativa Sistema Solar 3D."""
    return render(request, 'portfolio/sistemasolar.html')


def slug_detail(request, slug: str):
    """Resolve URLs diretas na raiz (/<slug>/) para Projetos ou Páginas personalizadas."""
    lang = get_current_lang(request)
    site_config = _localize_site_config(SiteConfig.get_solo(), lang)

    project = (
        Project.objects.prefetch_related(
            'sections',
            'gallery_images',
            'tech_resources',
            'extra_tabs',
            'versions',
            'colaboradores__experiencias',
        )
        .filter(slug=slug, publicado=True)
        .first()
    )
    if project is not None:
        sections = [
            {
                'titulo': sec.tr('titulo', lang),
                'itens': sec.get_itens_list(lang),
            }
            for sec in project.sections.all()
        ]
        gallery_images = [
            {
                'imagem': img.imagem,
                'alt': img.tr('alt', lang),
                'titulo': img.tr('titulo', lang),
                'descricao': img.tr('descricao', lang),
            }
            for img in project.gallery_images.all()
        ]
        tech_resources = [
            {
                'rotulo': res.tr('rotulo', lang),
                'valor': res.tr('valor', lang),
            }
            for res in project.tech_resources.all()
        ]
        extra_tabs = [
            {
                'slug_aba': tab.slug_aba,
                'titulo_aba': tab.tr('titulo_aba', lang),
                'titulo_conteudo': tab.tr('titulo_conteudo', lang),
                'itens': tab.get_itens_list(lang),
                'badges': tab.get_badges_list(lang),
            }
            for tab in project.extra_tabs.all()
        ]
        versions = [
            {
                'tag': ver.tag,
                'data': ver.data,
                'titulo': ver.tr('titulo', lang),
                'descricao': ver.tr('descricao', lang),
                'badges': ver.get_badges_list(),
                'is_atual': ver.is_atual,
                'target_url': ver.get_target_url(),
                'display_label': ver.get_display_label(),
                'link_texto': ver.tr('link_texto', lang),
            }
            for ver in project.versions.all()
        ]

        active_members = [m for m in project.colaboradores.all() if m.ativo]
        colaboradores = [
            {
                'pk': m.pk,
                'nome': m.nome,
                'cargo': m.tr('cargo', lang),
                'foto': m.foto,
                'descricao_curta': m.tr('descricao_curta', lang),
                'github_url': m.github_url,
                'linkedin_url': m.linkedin_url,
                'portfolio_url': m.portfolio_url,
            }
            for m in active_members
        ]
        colaboradores_data = [m.to_modal_dict(lang) for m in active_members]
        badges_recursos = project.get_badges_recursos_list(lang)

        nota_tecnica = project.tr('nota_tecnica', lang)
        has_github = project.mostrar_aba_github
        has_colaboradores = bool(colaboradores)
        has_gallery = bool(gallery_images)
        has_resources = bool(tech_resources or badges_recursos or nota_tecnica)
        has_versions = bool(versions)
        has_docs = (
            has_github
            or has_colaboradores
            or has_gallery
            or has_resources
            or bool(extra_tabs)
            or has_versions
        )

        default_tab = _determine_default_tab(
            has_github=has_github,
            has_colaboradores=has_colaboradores,
            has_gallery=has_gallery,
            has_resources=has_resources,
            extra_tabs=extra_tabs,
            has_versions=has_versions,
        )

        project_data = {
            'nome': project.tr('nome', lang),
            'subtitulo': project.tr('subtitulo', lang),
            'intro': project.get_intro(lang),
            'imagem': project.imagem,
            'imagem_alt': project.imagem_alt or project.tr('nome', lang),
            'mostrar_destaque': project.mostrar_destaque,
            'destaque_titulo': project.tr('destaque_titulo', lang),
            'destaque_texto': project.tr('destaque_texto', lang),
            'destaque_icone': project.destaque_icone,
            'mostrar_link_externo': project.mostrar_link_externo,
            'link_externo': project.link_externo,
            'link_externo_texto': project.tr('link_externo_texto', lang),
            'link_externo_icone': project.link_externo_icone,
            'github_usuario': project.github_usuario,
            'github_repositorio': project.github_repositorio,
            'galeria_intro': project.tr('galeria_intro', lang),
            'recursos_titulo': project.tr('recursos_titulo', lang),
            'nota_tecnica': nota_tecnica,
        }

        return render(
            request,
            'portfolio/project_detail.html',
            {
                'site_config': site_config,
                'project': project_data,
                'sections': sections,
                'badges_descricao': project.get_badges_descricao_list(lang),
                'colaboradores': colaboradores,
                'colaboradores_data': colaboradores_data,
                'gallery_images': gallery_images,
                'tech_resources': tech_resources,
                'badges_recursos': badges_recursos,
                'extra_tabs': extra_tabs,
                'versions': versions,
                'has_github': has_github,
                'has_colaboradores': has_colaboradores,
                'has_gallery': has_gallery,
                'has_resources': has_resources,
                'has_versions': has_versions,
                'has_docs': has_docs,
                'default_tab': default_tab,
            },
        )

    custom_page = CustomPage.objects.filter(slug=slug, publicada=True).first()
    if custom_page is not None:
        return render(
            request,
            'portfolio/custom_page.html',
            {
                'site_config': site_config,
                'page': {
                    'titulo': custom_page.tr('titulo', lang),
                    'subtitulo': custom_page.tr('subtitulo', lang),
                    'imagem': custom_page.imagem,
                },
                'paragraphs': custom_page.get_paragraphs(lang),
            },
        )

    raise Http404('Projeto ou página não encontrada.')


def _is_within_dir(base_dir: Path, target: Path) -> bool:
    """Garante que o caminho resolvido não escape do diretório base."""
    try:
        return target.resolve().is_relative_to(base_dir.resolve())
    except OSError:
        return False


def _resolve_legacy_file(version_dir: Path, subpath: str) -> tuple[Path | None, int]:
    """Resolve um caminho dentro de legacy_versions/<versao>/ imitando try_files."""
    clean = subpath.strip('/')
    parts = Path(clean).parts
    if any(part == '..' or part.startswith('.') for part in parts):
        return None, 404

    if not clean:
        candidates = [version_dir / 'index.html']
    else:
        candidates = [
            version_dir / clean,
            version_dir / clean / 'index.html',
            version_dir / f'{clean}.html',
            version_dir / 'pages' / f'{clean}.html',
        ]

    for candidate in candidates:
        if _is_within_dir(version_dir, candidate) and candidate.is_file():
            return candidate, 200

    fallback_404 = version_dir / '404.html'
    if _is_within_dir(version_dir, fallback_404) and fallback_404.is_file():
        return fallback_404, 404

    return None, 404


def _rewrite_legacy_text(file_path: Path, version: str, text: str) -> str:
    """Reescreve caminhos absolutos da raiz para /versoes/<versao>/ mantendo a navegação isolada."""
    base = f'/versoes/{version}'
    suffix = file_path.suffix.lower()

    if suffix in ('.html', '.htm'):
        return re.sub(
            r'(href|src|data-img-src|data-img)=(["\'])/(?!/|versoes/)',
            rf'\1=\2{base}/',
            text,
            flags=re.IGNORECASE,
        )
    if suffix == '.json':
        return re.sub(
            r'("(?:url|imagem)"\s*:\s*")/(?!/|versoes/)',
            rf'\1{base}/',
            text,
        )
    if suffix == '.js':
        return re.sub(
            r'(["\'])/(assets/|images/|projects\.json)',
            rf'\1{base}/\2',
            text,
        )
    return text


@xframe_options_sameorigin
def legacy_version_serve(request, version: str, subpath: str = ''):
    """Serve versões estáticas antigas copiadas em legacy_versions/<version>/ sem sair do projeto."""
    root_dir = Path(settings.LEGACY_VERSIONS_ROOT).resolve()
    version_dir = (root_dir / version).resolve()
    if version_dir.parent != root_dir or not version_dir.is_dir():
        raise Http404('Versão não encontrada.')

    target, status_code = _resolve_legacy_file(version_dir, subpath)
    if target is None:
        raise Http404('Arquivo não encontrado nesta versão.')

    content_type, _ = mimetypes.guess_type(str(target))
    suffix = target.suffix.lower()

    if suffix in REWRITABLE_TEXT_SUFFIXES:
        raw_text = target.read_text(encoding='utf-8', errors='replace')
        rewritten = _rewrite_legacy_text(target, version, raw_text)
        default_types = {
            '.html': 'text/html; charset=utf-8',
            '.htm': 'text/html; charset=utf-8',
            '.json': 'application/json; charset=utf-8',
            '.js': 'application/javascript; charset=utf-8',
        }
        return HttpResponse(
            rewritten,
            content_type=content_type or default_types.get(suffix, 'text/plain; charset=utf-8'),
            status=status_code,
        )

    return FileResponse(
        target.open('rb'),
        content_type=content_type or 'application/octet-stream',
    )
