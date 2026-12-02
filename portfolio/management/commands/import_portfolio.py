import json
import re
import shutil
from pathlib import Path

from bs4 import BeautifulSoup
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from portfolio.models import (
    AboutExperience,
    AboutHeaderTag,
    AboutInfoItem,
    AboutProfile,
    Certificate,
    Project,
    ProjectExtraTab,
    ProjectGalleryImage,
    ProjectSection,
    ProjectTechResource,
    ProjectVersion,
    SiteConfig,
    Skill,
    SkillCategory,
    TeamMember,
    TeamMemberExperience,
)

STANDARD_TABS = {'github', 'colaboradores', 'galeria', 'recursos', 'versoes'}

SEED_TEAM_MEMBERS = [
    {
        'nome': 'Felipe Gomes da Silva',
        'cargo': 'Desenvolvedor Back End',
        'foto_asset': 'assets/images/felipe.jpeg',
        'localizacao': 'Itu, SP',
        'github_url': 'https://github.com/felipegomes12',
        'linkedin_url': 'https://www.linkedin.com/in/felipe-gomes-da-silva-48255127a/',
        'portfolio_url': 'https://portfolio.felipegds.com/',
        'descricao_curta': 'Especialista em ambientes Linux e automação via Ansible e Shell Script.',
        'bio': (
            'Sou apaixonado por tecnologia e desenvolvimento, com foco em criar soluções práticas e eficientes '
            'usando Python, Django, JavaScript e automações para servidores Linux. Tenho experiência com integração '
            'de APIs, otimização de sistemas e infraestrutura web, além de gostar de explorar novas tecnologias, '
            'games e emulação. Busco sempre aprender mais e transformar ideias em projetos funcionais e bem estruturados.'
        ),
        'competencias': 'Python, Django, JavaScript, Linux / Ubuntu Server, APIs REST, MySQL',
        'mostrar_em_sobremim': True,
        'ordem': 1,
        'experiencias': [
            {
                'ordem': 1,
                'cargo': 'Desenvolvedor Full Stack',
                'empresa': 'AutoEquip',
                'periodo': '2023-2025',
                'descricao': (
                    'Atuação como desenvolvedor Full Stack e suporte técnico, realizando desenvolvimento e manutenção '
                    'de sistemas web, integração de APIs, gerenciamento de banco de dados e infraestrutura Linux. '
                    'Responsável também pelo suporte aos usuários, resolução de problemas técnicos, monitoramento '
                    'de serviços e otimização de processos internos.'
                ),
            },
        ],
    },
    {
        'nome': 'Lucas Carvalho',
        'cargo': 'Server-Side Developer',
        'foto_asset': 'assets/images/LucasCarvalho.png',
        'localizacao': 'DF',
        'github_url': 'https://github.com/lucascarvalho-devv',
        'linkedin_url': '',
        'portfolio_url': '',
        'descricao_curta': (
            'Especialista no desenvolvimento de sistemas backend robustos, APIs e interfaces de servidor em Python.'
        ),
        'bio': (
            'Desenvolvedor apaixonado por arquiteturas escaláveis e construção de sistemas backend robustos. '
            'Especialista em Server-Side, focado em resolver problemas complexos com código limpo e eficiente. '
            'Tenho experiência com desenvolvimento de interfaces em Python e integração de tecnologias para '
            'otimizar regras de negócio e fluxos de dados.'
        ),
        'competencias': 'Python, Flask, Java, Backend, APIs REST',
        'mostrar_em_sobremim': True,
        'ordem': 2,
        'experiencias': [
            {
                'ordem': 1,
                'cargo': 'Suporte N1/N2',
                'empresa': 'Atacadão',
                'periodo': '2022 – Atual',
                'descricao': (
                    'Atendimento e suporte técnico de níveis 1 e 2. Resolução de incidentes, manutenção de sistemas '
                    'e auxílio direto aos usuários, garantindo o funcionamento contínuo e a estabilidade da operação '
                    'da rede de supermercados.'
                ),
            },
        ],
    },
]


SEED_ABOUT_PROFILE = {
    'titulo': 'Sobre Mim',
    'titulo_en': 'About Me',
    'subtitulo': 'Profissional de TI · Infraestrutura · Automação · Desenvolvedor',
    'subtitulo_en': 'IT Professional · Infrastructure · Automation · Developer',
    'foto_asset': 'assets/images/thalison.jpg',
    'bio': (
        'Olá! Sou Thalison Nunes, profissional especializado em infraestrutura de TI com foco em virtualização, '
        'redes, storage e automação de ambientes. Atuo há mais de 5 anos na área, sempre buscando implementar '
        'soluções que sejam robustas, seguras e escaláveis.\n\n'
        'Minha experiência abrange desde a administração de ambientes Proxmox com alta disponibilidade, '
        'configuração de redes corporativas e VPNs, até a automação de processos com scripts e ferramentas '
        'DevOps como Docker.\n\n'
        'Sou apaixonado por tecnologia e pelo desafio constante de aprender novas ferramentas. Acredito que '
        'uma infraestrutura bem planejada é a base de qualquer operação de sucesso — e é exatamente isso que '
        'me motiva a ir além no dia a dia.'
    ),
    'bio_en': (
        'Hello! I am Thalison Nunes, an IT infrastructure specialist focused on virtualization, networking, '
        'storage, and environment automation. With over 5 years of experience, I build robust, secure, '
        'and scalable solutions.\n\n'
        'My experience spans high-availability Proxmox clusters, corporate network architecture and VPNs, '
        'all the way to process automation with scripts and DevOps tools such as Docker.\n\n'
        'I am passionate about technology and continuously learning new tools. I believe a well-planned '
        'infrastructure is the foundation of every successful operation — and that drives me to go further every day.'
    ),
    'header_tags': [
        {'ordem': 1, 'icone': 'fas fa-server', 'texto': 'Infraestrutura', 'texto_en': 'Infrastructure'},
        {'ordem': 2, 'icone': 'fas fa-network-wired', 'texto': 'Redes', 'texto_en': 'Networking'},
        {'ordem': 3, 'icone': 'fas fa-shield-alt', 'texto': 'Segurança', 'texto_en': 'Security'},
        {'ordem': 4, 'icone': 'fas fa-robot', 'texto': 'Automação', 'texto_en': 'Automation'},
    ],
    'info_items': [
        {'ordem': 1, 'icone': 'fas fa-map-marker-alt', 'rotulo': 'Localização', 'rotulo_en': 'Location', 'valor': 'Rio Grande, RS', 'valor_en': 'Rio Grande, RS'},
        {'ordem': 2, 'icone': 'fas fa-briefcase', 'rotulo': 'Área', 'rotulo_en': 'Field', 'valor': 'Infra / Developer', 'valor_en': 'Infra / Developer'},
        {'ordem': 3, 'icone': 'fas fa-clock', 'rotulo': 'Experiência', 'rotulo_en': 'Experience', 'valor': '+5 anos', 'valor_en': '+5 years'},
        {'ordem': 4, 'icone': 'fas fa-graduation-cap', 'rotulo': 'Formação', 'rotulo_en': 'Education', 'valor': 'Tecnólogo em TI', 'valor_en': 'IT Technologist'},
        {'ordem': 5, 'icone': 'fa-solid fa-laptop-code', 'rotulo': 'Desenvolvedor', 'rotulo_en': 'Developer', 'valor': 'Front End', 'valor_en': 'Front End'},
    ],
}

SEED_SKILL_CATEGORIES = [
    {
        'ordem': 1,
        'nome': 'Virtualização & Cloud',
        'nome_en': 'Virtualization & Cloud',
        'icone': 'fas fa-server',
        'skills': [
            {'ordem': 1, 'nome': 'Proxmox VE', 'nome_en': 'Proxmox VE', 'nivel': 90},
            {'ordem': 2, 'nome': 'VirtualBox', 'nome_en': 'VirtualBox', 'nivel': 75},
            {'ordem': 3, 'nome': 'Docker / LXC', 'nome_en': 'Docker / LXC', 'nivel': 85},
        ],
    },
    {
        'ordem': 2,
        'nome': 'Redes & Segurança',
        'nome_en': 'Networking & Security',
        'icone': 'fas fa-network-wired',
        'skills': [
            {'ordem': 1, 'nome': 'pfSense', 'nome_en': 'pfSense', 'nivel': 88},
            {'ordem': 2, 'nome': 'VPN (WireGuard)', 'nome_en': 'VPN (WireGuard)', 'nivel': 80},
            {'ordem': 3, 'nome': 'Firewall & VLAN (pfSense)', 'nome_en': 'Firewall & VLAN (pfSense)', 'nivel': 82},
        ],
    },
    {
        'ordem': 3,
        'nome': 'Automação & SO',
        'nome_en': 'Automation & OS',
        'icone': 'fas fa-terminal',
        'skills': [
            {'ordem': 1, 'nome': 'Linux (Debian/Ubuntu)', 'nome_en': 'Linux (Debian/Ubuntu)', 'nivel': 92},
            {'ordem': 2, 'nome': 'Scripts', 'nome_en': 'Scripts', 'nivel': 78},
            {'ordem': 3, 'nome': 'Windows Server', 'nome_en': 'Windows Server', 'nivel': 65},
        ],
    },
    {
        'ordem': 4,
        'nome': 'Storage & Backup',
        'nome_en': 'Storage & Backup',
        'icone': 'fas fa-database',
        'skills': [
            {'ordem': 1, 'nome': 'ZFS / Ceph', 'nome_en': 'ZFS / Ceph', 'nivel': 80},
            {'ordem': 2, 'nome': 'TrueNAS / NFS / SMB', 'nome_en': 'TrueNAS / NFS / SMB', 'nivel': 85},
            {'ordem': 3, 'nome': 'Proxmox Backup Server', 'nome_en': 'Proxmox Backup Server', 'nivel': 88},
        ],
    },
]

SEED_ABOUT_EXPERIENCES = [
    {
        'ordem': 1,
        'cargo': 'Analista de Sistemas',
        'cargo_en': 'Systems Analyst',
        'empresa': 'Digitech Soluções em TI',
        'periodo': '2024 – Atual',
        'periodo_en': '2024 – Present',
        'descricao': (
            'Responsável pela administração, manutenção e otimização de ambientes virtualizados utilizando '
            'Proxmox VE em cluster de alta disponibilidade, garantindo estabilidade, desempenho e continuidade '
            'dos serviços. Atuação na implementação de políticas de backup, monitoramento de infraestrutura e '
            'automação de deploys através de scripts. Experiência na criação, implantação e manutenção de '
            'sistemas web corporativos, incluindo soluções de gerenciamento como GLPI, além da configuração de '
            'servidores Linux, bancos de dados, proxy reverso e integração de serviços para ambientes de produção.'
        ),
        'descricao_en': (
            'Responsible for administering, maintaining, and optimizing virtualized environments using '
            'Proxmox VE in high-availability clusters, ensuring stability, performance, and service continuity. '
            'Experienced in backup policies, infrastructure monitoring, script-based deployment automation, '
            'corporate web systems such as GLPI, Linux servers, databases, reverse proxies, and production service integration.'
        ),
        'tags': 'Proxmox, Full Stack, Backup, Linux, Monitoramento',
        'tags_en': 'Proxmox, Full Stack, Backup, Linux, Monitoring',
    },
    {
        'ordem': 2,
        'cargo': 'Técnico em Manutenção de Computadores',
        'cargo_en': 'Computer Maintenance Technician',
        'empresa': 'Digitech Soluções em TI',
        'periodo': '2023 – 2024',
        'periodo_en': '2023 – 2024',
        'descricao': (
            'Responsável pela configuração, administração e manutenção de redes corporativas, atuando com switches '
            'gerenciáveis, segmentação de rede através de VLANs e implementação de políticas de roteamento para '
            'otimização do tráfego e aumento da segurança. Experiência na implantação e gerenciamento de VPNs '
            'site-to-site e acesso remoto, garantindo comunicação segura entre filiais, servidores e usuários '
            'externos. Atuação na administração de firewalls pfSense, incluindo criação de regras de acesso, NAT, '
            'balanceamento de carga, failover de links, controle de banda, monitoramento de tráfego e aplicação '
            'de políticas de segurança perimetral para proteção da infraestrutura contra acessos indevidos e ameaças externas.'
        ),
        'descricao_en': (
            'Configured and maintained corporate networks with managed switches, VLAN segmentation, and routing '
            'policies. Implemented site-to-site and remote-access VPNs and managed pfSense firewalls including '
            'access rules, NAT, load balancing, link failover, traffic shaping, and perimeter security.'
        ),
        'tags': 'pfSense, VLAN, VPN, Switching',
        'tags_en': 'pfSense, VLAN, VPN, Switching',
    },
    {
        'ordem': 3,
        'cargo': 'Auxiliar Técnico',
        'cargo_en': 'Technical Assistant',
        'empresa': 'Digitech Soluções em TI',
        'periodo': '2021 – 2023',
        'periodo_en': '2021 – 2023',
        'descricao': (
            'Atuação em suporte técnico de nível 1 e 2, realizando atendimento presencial e remoto a usuários '
            'internos para resolução de incidentes relacionados a hardware, software, rede e sistemas corporativos. '
            'Experiência na configuração, manutenção e troubleshooting de estações de trabalho Windows e Linux, '
            'impressoras, dispositivos de rede e periféricos. Administração básica de servidores Windows, incluindo '
            'gerenciamento de usuários, permissões, compartilhamentos de rede, serviços e políticas de acesso. '
            'Participação em rotinas de backup, monitoramento de serviços e manutenção preventiva da infraestrutura '
            'de TI, visando garantir disponibilidade e continuidade operacional.'
        ),
        'descricao_en': (
            'Provided L1/L2 technical support on-site and remotely across hardware, software, networking, '
            'and corporate systems. Maintained Windows and Linux workstations, Windows Server users/permissions/shares, '
            'backup routines, service monitoring, and hardware inventory.'
        ),
        'tags': 'Windows Server, Active Directory, Suporte N1/N2, Help Desk, Hardware',
        'tags_en': 'Windows Server, Active Directory, L1/L2 Support, Help Desk, Hardware',
    },
    {
        'ordem': 4,
        'cargo': 'Estágio',
        'cargo_en': 'IT Intern',
        'empresa': 'Digitech Soluções em TI',
        'periodo': '2020 – 2021',
        'periodo_en': '2020 – 2021',
        'descricao': (
            'Atuação no atendimento e resolução de chamados de infraestrutura de TI, realizando diagnóstico e '
            'solução de problemas relacionados a redes, servidores, sistemas operacionais e dispositivos corporativos. '
            'Experiência na instalação, configuração e manutenção de servidores Windows e Linux, incluindo serviços '
            'de rede, permissões de acesso, compartilhamentos, monitoramento e suporte a aplicações internas.'
        ),
        'descricao_en': (
            'Handled IT infrastructure support tickets, troubleshooting network, server, OS, and corporate device issues. '
            'Assisted with Windows/Linux server setup, network equipment maintenance, and end-user support.'
        ),
        'tags': 'Windows Server, Active Directory, Suporte',
        'tags_en': 'Windows Server, Active Directory, Support',
    },
]

SEED_CERTIFICATES = [
    {
        'ordem': 1,
        'titulo': 'Certificado de Fundamentos em IA da Nvidia',
        'titulo_en': 'Nvidia AI Fundamentals Certificate',
        'tipo': 'Certificado',
        'tipo_en': 'Certificate',
        'instituicao': 'Nvidia',
        'ano': '2026',
        'img_asset': 'assets/images/certs/CertificadoNvidiaIA.jpg',
        'legenda': 'Certificado de Fundamentos em IA · Nvidia · 2026',
        'legenda_en': 'Nvidia AI Fundamentals Certificate · Nvidia · 2026',
    },
    {
        'ordem': 2,
        'titulo': 'PVE / PBS / Debian / Truenas',
        'titulo_en': 'PVE / PBS / Debian / TrueNAS',
        'tipo': 'Certificado',
        'tipo_en': 'Certificate',
        'instituicao': 'Udemy',
        'ano': '2026',
        'img_asset': 'assets/images/certs/cert-proxmox.jpg',
        'legenda': 'Certificado Proxmox VE Administration · Proxmox Server Solutions · 2025',
        'legenda_en': 'Proxmox VE Administration Certificate · Proxmox Server Solutions · 2025',
    },
    {
        'ordem': 3,
        'titulo': 'Firewall PfSense',
        'titulo_en': 'pfSense Firewall',
        'tipo': 'Certificado',
        'tipo_en': 'Certificate',
        'instituicao': 'Udemy',
        'ano': '2026',
        'img_asset': 'assets/images/certs/cert-pfsense.jpg',
        'legenda': 'Certificado PfSense Avançado · Udemy · 2025',
        'legenda_en': 'Advanced pfSense Certificate · Udemy · 2025',
    },
    {
        'ordem': 4,
        'titulo': 'Treinamentos Ético Comportamental',
        'titulo_en': 'Ethics & Behavioral Training',
        'tipo': 'Certificado',
        'tipo_en': 'Certificate',
        'instituicao': 'Digitech',
        'ano': '2026',
        'img_asset': 'assets/images/certs/cert-relacao.jpg',
        'legenda': 'Certificado Ético Comportamental · Digitech · 2026',
        'legenda_en': 'Ethics & Behavioral Certificate · Digitech · 2026',
    },
    {
        'ordem': 5,
        'titulo': 'Gestão de Chamados e Atendimentos',
        'titulo_en': 'Ticket & Support Management',
        'tipo': 'Certificado',
        'tipo_en': 'Certificate',
        'instituicao': 'Digitech',
        'ano': '2025',
        'img_asset': 'assets/images/certs/cert-gestao.jpg',
        'legenda': 'Certificado Gestão de Chamados e Atendimentos · Digitech · 2025',
        'legenda_en': 'Ticket & Support Management Certificate · Digitech · 2025',
    },
    {
        'ordem': 6,
        'titulo': 'Conclusão Estágio',
        'titulo_en': 'Internship Completion',
        'tipo': 'Certificado',
        'tipo_en': 'Certificate',
        'instituicao': 'Digitech',
        'ano': '2025',
        'img_asset': 'assets/images/certs/cert-estagio.png',
        'legenda': 'Certificado Conclusão de Estágio · Digitech · 2025',
        'legenda_en': 'Internship Completion Certificate · Digitech · 2025',
    },
    {
        'ordem': 7,
        'titulo': 'Protocolos, Compliance e Regulamentos',
        'titulo_en': 'Protocols, Compliance & Regulations',
        'tipo': 'Certificado',
        'tipo_en': 'Certificate',
        'instituicao': 'Digitech',
        'ano': '2026',
        'img_asset': 'assets/images/certs/cert-protocolos.jpg',
        'legenda': 'Certificado Protocolos, Compliance e Regulamentos · Digitech · 2026',
        'legenda_en': 'Protocols, Compliance & Regulations Certificate · Digitech · 2026',
    },
]


def _seed_about_section() -> dict[str, int]:
    """Popula o perfil, habilidades, experiências e certificados do Sobre Mim de forma idempotente."""
    about_photo = _copy_asset_to_media(SEED_ABOUT_PROFILE['foto_asset'], 'about')
    profile = AboutProfile.get_solo()
    profile.titulo = SEED_ABOUT_PROFILE['titulo']
    profile.titulo_en = SEED_ABOUT_PROFILE['titulo_en']
    profile.subtitulo = SEED_ABOUT_PROFILE['subtitulo']
    profile.subtitulo_en = SEED_ABOUT_PROFILE['subtitulo_en']
    if about_photo:
        profile.foto = about_photo
    profile.bio = SEED_ABOUT_PROFILE['bio']
    profile.bio_en = SEED_ABOUT_PROFILE['bio_en']
    profile.save()

    profile.header_tags.all().delete()
    for tag in SEED_ABOUT_PROFILE['header_tags']:
        AboutHeaderTag.objects.create(profile=profile, **tag)

    profile.info_items.all().delete()
    for item in SEED_ABOUT_PROFILE['info_items']:
        AboutInfoItem.objects.create(profile=profile, **item)

    skills_count = 0
    for cat_data in SEED_SKILL_CATEGORIES:
        cat, _ = SkillCategory.objects.update_or_create(
            nome=cat_data['nome'],
            defaults={
                'nome_en': cat_data['nome_en'],
                'icone': cat_data['icone'],
                'ordem': cat_data['ordem'],
                'ativo': True,
            },
        )
        cat.skills.all().delete()
        for sk in cat_data['skills']:
            Skill.objects.create(category=cat, **sk)
            skills_count += 1

    for exp_data in SEED_ABOUT_EXPERIENCES:
        AboutExperience.objects.update_or_create(
            cargo=exp_data['cargo'],
            empresa=exp_data['empresa'],
            periodo=exp_data['periodo'],
            defaults={
                'cargo_en': exp_data['cargo_en'],
                'periodo_en': exp_data['periodo_en'],
                'descricao': exp_data['descricao'],
                'descricao_en': exp_data['descricao_en'],
                'tags': exp_data['tags'],
                'tags_en': exp_data['tags_en'],
                'ordem': exp_data['ordem'],
                'ativo': True,
            },
        )

    for cert_data in SEED_CERTIFICATES:
        cert_img = _copy_asset_to_media(cert_data['img_asset'], 'certs')
        Certificate.objects.update_or_create(
            titulo=cert_data['titulo'],
            defaults={
                'titulo_en': cert_data['titulo_en'],
                'tipo': cert_data['tipo'],
                'tipo_en': cert_data['tipo_en'],
                'instituicao': cert_data['instituicao'],
                'ano': cert_data['ano'],
                'imagem': cert_img,
                'legenda': cert_data['legenda'],
                'legenda_en': cert_data['legenda_en'],
                'ordem': cert_data['ordem'],
                'ativo': True,
            },
        )

    return {
        'skills': skills_count,
        'experiences': len(SEED_ABOUT_EXPERIENCES),
        'certificates': len(SEED_CERTIFICATES),
    }


def _clean_text(text: str) -> str:
    return re.sub(r'\s+', ' ', text or '').strip()


def _copy_asset_to_media(rel_or_abs_path: str, subdir: str) -> str:
    """Copia uma imagem de assets/ para media/<subdir>/ de forma idempotente."""
    if not rel_or_abs_path:
        return ''
    cleaned = rel_or_abs_path.lstrip('/')
    source_path = Path(settings.BASE_DIR) / cleaned
    if not source_path.is_file():
        return ''

    target_dir = Path(settings.MEDIA_ROOT) / subdir
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / source_path.name
    if not target_path.exists() or target_path.stat().st_size != source_path.stat().st_size:
        shutil.copy2(source_path, target_path)
    return f'{subdir}/{source_path.name}'


def _extract_li_line(li) -> str:
    strong = li.find('strong')
    if strong:
        label = _clean_text(strong.get_text()).rstrip(':')
        strong.extract()
        rest = _clean_text(li.get_text()).lstrip(':').strip()
        return f'{label}: {rest}' if rest else label
    return _clean_text(li.get_text())


def _extract_github_credentials(html_text: str, slug: str) -> tuple[str, str]:
    user_match = re.search(r'SEU_USUARIO\s*=\s*["\']([^"\']*)["\']', html_text)
    repo_match = re.search(r'SEU_REPOSITORIO\s*=\s*["\']([^"\']*)["\']', html_text)
    user = user_match.group(1).strip() if user_match else ''
    repo = repo_match.group(1).strip() if repo_match else ''
    if not user and not repo and slug == 'portfolio':
        return 'thalisonnunes20', 'portfolio'
    return user, repo


LEGACY_MEMBER_INDEX_MAP = {
    '0': 'Felipe Gomes da Silva',
    '2': 'Lucas Carvalho',
}


def _extract_callout_and_link(desc_box) -> dict:
    """Extrai caixa de destaque (callout) e botão de link externo de .descricao-detalhada."""
    result = {
        'destaque_titulo': '',
        'destaque_texto': '',
        'destaque_icone': 'fas fa-star',
        'link_externo': '',
        'link_externo_texto': '',
        'link_externo_icone': 'fas fa-external-link-alt',
    }
    if not desc_box:
        return result

    for div in desc_box.find_all('div', recursive=False):
        style = div.get('style', '')
        if 'border-left' in style:
            icon_el = div.find('i')
            if icon_el and icon_el.get('class'):
                result['destaque_icone'] = ' '.join(icon_el.get('class'))
                icon_el.extract()
            strong_el = div.find('strong')
            if strong_el:
                result['destaque_titulo'] = _clean_text(strong_el.get_text()).rstrip(':')
                strong_el.extract()
            result['destaque_texto'] = _clean_text(div.get_text()).lstrip(':').strip()

        link_el = div.find('a', href=True)
        if link_el:
            href = link_el.get('href', '').strip()
            if href.startswith(('http://', 'https://')):
                result['link_externo'] = href
                link_icon = link_el.find('i')
                if link_icon and link_icon.get('class'):
                    result['link_externo_icone'] = ' '.join(link_icon.get('class'))
                    link_icon.extract()
                result['link_externo_texto'] = _clean_text(link_el.get_text())

    return result


def _parse_project_html(slug: str, html_path: Path) -> dict:
    if not html_path.is_file():
        return {}

    html_text = html_path.read_text(encoding='utf-8')
    soup = BeautifulSoup(html_text, 'html.parser')

    header_p = soup.select_one('header p')
    desc_p = soup.select_one('.description-container > p')
    badges_desc = [_clean_text(b.get_text()) for b in soup.select('.descricao-detalhada .badge')]
    badges_rec = [_clean_text(b.get_text()) for b in soup.select('#tab-recursos .badge')]
    rec_title_el = soup.select_one('#tab-recursos h3')
    note_el = soup.select_one('#tab-recursos .github-note')
    gal_intro_el = soup.select_one('#tab-galeria > p')

    note_text = _clean_text(note_el.get_text()) if note_el else ''
    if note_text.lower().startswith('nota:'):
        note_text = note_text[5:].strip()

    gh_user, gh_repo = _extract_github_credentials(html_text, slug)
    has_gh_tab = bool(soup.select_one('.tab-btn[data-tab="github"]'))

    colab_el = soup.select_one('#colaboradores-container')
    colab_names = []
    if colab_el and colab_el.get('data-members'):
        for raw_idx in colab_el['data-members'].split(','):
            mapped = LEGACY_MEMBER_INDEX_MAP.get(raw_idx.strip())
            if mapped:
                colab_names.append(mapped)

    sections = []
    desc_box = soup.select_one('.descricao-detalhada')
    callout_and_link = _extract_callout_and_link(desc_box)
    if desc_box:
        for idx, h3 in enumerate(desc_box.find_all('h3'), start=1):
            ul = h3.find_next_sibling('ul')
            lines = [_extract_li_line(li) for li in ul.find_all('li')] if ul else []
            sections.append({
                'ordem': idx,
                'titulo': _clean_text(h3.get_text()),
                'itens': '\n'.join(line for line in lines if line),
            })

    gallery = []
    for idx, item in enumerate(soup.select('#tab-galeria .galeria-item'), start=1):
        img_el = item.find('img')
        img_src = img_el.get('src', '') if img_el else item.get('data-img-src', '')
        img_alt = img_el.get('alt', '') if img_el else item.get('data-img-alt', '')
        desc_el = item.select_one('.galeria-descricao')
        title = ''
        desc = ''
        if desc_el:
            strong = desc_el.find('strong')
            if strong:
                title = _clean_text(strong.get_text())
                strong.extract()
            desc = _clean_text(desc_el.get_text())
        gallery.append({
            'ordem': idx,
            'src': img_src,
            'alt': _clean_text(img_alt),
            'titulo': title,
            'descricao': desc,
        })

    resources = []
    for idx, li in enumerate(soup.select('#tab-recursos ul li'), start=1):
        line = _extract_li_line(li)
        if ':' in line:
            rotulo, valor = line.split(':', 1)
            resources.append({'ordem': idx, 'rotulo': rotulo.strip(), 'valor': valor.strip()})
        elif line:
            resources.append({'ordem': idx, 'rotulo': 'Recurso', 'valor': line})

    extra_tabs = []
    for idx, btn in enumerate(soup.select('.tab-btn'), start=1):
        tab_slug = (btn.get('data-tab') or '').strip()
        if not tab_slug or tab_slug in STANDARD_TABS:
            continue
        tab_pane = soup.select_one(f'#tab-{tab_slug}')
        if not tab_pane:
            continue
        h3 = tab_pane.find('h3')
        lines = [_extract_li_line(li) for li in tab_pane.select('ul li')]
        tab_badges = [_clean_text(b.get_text()) for b in tab_pane.select('.badge')]
        extra_tabs.append({
            'ordem': idx,
            'slug_aba': tab_slug,
            'titulo_aba': _clean_text(btn.get_text()),
            'titulo_conteudo': _clean_text(h3.get_text()) if h3 else '',
            'itens': '\n'.join(line for line in lines if line),
            'badges': ', '.join(tab_badges),
        })

    versions = []
    for idx, card in enumerate(soup.select('#tab-versoes .versao-card'), start=1):
        tag_el = card.select_one('.versao-tag')
        data_el = card.select_one('.versao-data')
        title_el = card.select_one('.versao-titulo')
        desc_el = card.select_one('.versao-desc')
        url_el = card.select_one('.versao-preview-url')
        btn_el = card.select_one('.versao-btn')
        v_badges = [_clean_text(b.get_text()) for b in card.select('.badge')]
        versions.append({
            'ordem': idx,
            'is_atual': 'versao-atual' in (card.get('class') or []),
            'tag': _clean_text(tag_el.get_text()) if tag_el else '',
            'data': _clean_text(data_el.get_text()) if data_el else '',
            'titulo': _clean_text(title_el.get_text()) if title_el else '',
            'descricao': _clean_text(desc_el.get_text()) if desc_el else '',
            'badges': ', '.join(v_badges),
            'preview_url': (btn_el.get('href') or '').strip() if btn_el else '',
            'preview_label': _clean_text(url_el.get_text()) if url_el else '',
            'link_texto': _clean_text(btn_el.get_text()) if btn_el else '',
        })

    if slug == 'portfolio' and versions:
        for ver in versions:
            if ver['tag'] == 'v2.0':
                ver['is_atual'] = False
                ver['pasta_local'] = 'v2'
                ver['preview_url'] = ''
                ver['preview_label'] = '/versoes/v2/'
                ver['link_texto'] = 'Abrir Portfólio v2.0'
                ver['link_texto_en'] = 'Open Portfolio v2.0'
            elif ver['tag'] == 'v1.0':
                ver['is_atual'] = False
                ver['pasta_local'] = 'v1'
                ver['preview_url'] = ''
                ver['preview_label'] = '/versoes/v1/'
                ver['link_texto'] = 'Abrir Portfólio v1.0'
                ver['link_texto_en'] = 'Open Portfolio v1.0'
        versions.insert(0, {
            'ordem': 0,
            'is_atual': True,
            'tag': 'v3.0',
            'data': '2026',
            'titulo': 'Portfólio Django + Admin',
            'descricao': (
                'Versão dinâmica construída em Django com SQLite, Django Admin para gestão '
                'de projetos, colaboradores e versões locais.'
            ),
            'badges': 'Django, Python, SQLite, WhiteNoise, Docker',
            'pasta_local': '',
            'preview_url': '',
            'preview_label': '',
            'link_texto': '',
        })
        for pos, ver in enumerate(versions, start=1):
            ver['ordem'] = pos

    return {
        'subtitulo': _clean_text(header_p.get_text()) if header_p else '',
        'descricao_intro': _clean_text(desc_p.get_text()) if desc_p else '',
        'badges_descricao': ', '.join(b for b in badges_desc if b),
        **callout_and_link,
        'colaboradores': colab_names,
        'github_usuario': gh_user,
        'github_repositorio': gh_repo,
        'mostrar_aba_github': has_gh_tab,
        'galeria_intro': _clean_text(gal_intro_el.get_text()) if gal_intro_el else '',
        'recursos_titulo': _clean_text(rec_title_el.get_text()) if rec_title_el else '',
        'badges_recursos': ', '.join(b for b in badges_rec if b),
        'nota_tecnica': note_text,
        'sections': sections,
        'gallery': gallery,
        'resources': resources,
        'extra_tabs': extra_tabs,
        'versions': versions,
    }


class Command(BaseCommand):
    help = 'Importa projetos de projects.json e pages/*.html para o SQLite de forma idempotente.'

    @transaction.atomic
    def handle(self, *args, **options):
        base_dir = Path(settings.BASE_DIR)
        projects_json_path = base_dir / 'projects.json'
        if not projects_json_path.is_file():
            self.stderr.write(self.style.ERROR('Arquivo projects.json não encontrado na raiz do projeto.'))
            return

        SiteConfig.get_solo()
        entries = json.loads(projects_json_path.read_text(encoding='utf-8'))

        counts = {
            'projects': 0,
            'sections': 0,
            'gallery': 0,
            'resources': 0,
            'extra_tabs': 0,
            'versions': 0,
            'team': 0,
        }

        members_by_name = {}
        for member_data in SEED_TEAM_MEMBERS:
            photo_path = _copy_asset_to_media(member_data['foto_asset'], 'team')
            member, _ = TeamMember.objects.update_or_create(
                nome=member_data['nome'],
                defaults={
                    'cargo': member_data['cargo'],
                    'foto': photo_path,
                    'localizacao': member_data['localizacao'],
                    'github_url': member_data['github_url'],
                    'linkedin_url': member_data['linkedin_url'],
                    'portfolio_url': member_data['portfolio_url'],
                    'descricao_curta': member_data['descricao_curta'],
                    'bio': member_data['bio'],
                    'competencias': member_data['competencias'],
                    'mostrar_em_sobremim': member_data['mostrar_em_sobremim'],
                    'ativo': True,
                    'ordem': member_data['ordem'],
                },
            )
            member.experiencias.all().delete()
            for exp in member_data['experiencias']:
                TeamMemberExperience.objects.create(member=member, **exp)
            members_by_name[member.nome] = member
            counts['team'] += 1

        for order_idx, entry in enumerate(entries, start=1):
            slug = entry['url'].strip('/').strip()
            html_path = base_dir / 'pages' / f'{slug}.html'
            parsed = _parse_project_html(slug, html_path)
            main_image = _copy_asset_to_media(entry.get('imagem', ''), 'projects')

            project, _ = Project.objects.update_or_create(
                slug=slug,
                defaults={
                    'nome': entry.get('nome', slug),
                    'subtitulo': parsed.get('subtitulo', ''),
                    'descricao_card': entry.get('descricao', ''),
                    'descricao_intro': parsed.get('descricao_intro', ''),
                    'imagem': main_image,
                    'imagem_alt': entry.get('alt', entry.get('nome', '')),
                    'tags_card': ', '.join(entry.get('tags', [])),
                    'badges_descricao': parsed.get('badges_descricao', ''),
                    'mostrar_destaque': bool(parsed.get('destaque_texto')),
                    'destaque_titulo': parsed.get('destaque_titulo', ''),
                    'destaque_texto': parsed.get('destaque_texto', ''),
                    'destaque_icone': parsed.get('destaque_icone', 'fas fa-star'),
                    'mostrar_link_externo': bool(parsed.get('link_externo')),
                    'link_externo': parsed.get('link_externo', ''),
                    'link_externo_texto': parsed.get('link_externo_texto', ''),
                    'link_externo_icone': parsed.get('link_externo_icone', 'fas fa-external-link-alt'),
                    'github_usuario': parsed.get('github_usuario', ''),
                    'github_repositorio': parsed.get('github_repositorio', ''),
                    'mostrar_aba_github': parsed.get('mostrar_aba_github', True),
                    'galeria_intro': parsed.get('galeria_intro', ''),
                    'recursos_titulo': parsed.get('recursos_titulo', ''),
                    'badges_recursos': parsed.get('badges_recursos', ''),
                    'nota_tecnica': parsed.get('nota_tecnica', ''),
                    'ordem': order_idx,
                    'publicado': True,
                    'destaque_home': True,
                },
            )
            if parsed.get('colaboradores'):
                linked = [members_by_name[n] for n in parsed['colaboradores'] if n in members_by_name]
                if linked:
                    project.colaboradores.set(linked)
            counts['projects'] += 1

            project.sections.all().delete()
            for sec in parsed.get('sections', []):
                ProjectSection.objects.create(project=project, **sec)
                counts['sections'] += 1

            project.gallery_images.all().delete()
            for gal in parsed.get('gallery', []):
                gal_media = _copy_asset_to_media(gal['src'], 'projects/gallery')
                if gal_media:
                    ProjectGalleryImage.objects.create(
                        project=project,
                        imagem=gal_media,
                        alt=gal['alt'],
                        titulo=gal['titulo'],
                        descricao=gal['descricao'],
                        ordem=gal['ordem'],
                    )
                    counts['gallery'] += 1

            project.tech_resources.all().delete()
            for res in parsed.get('resources', []):
                ProjectTechResource.objects.create(project=project, **res)
                counts['resources'] += 1

            project.extra_tabs.all().delete()
            for tab in parsed.get('extra_tabs', []):
                ProjectExtraTab.objects.create(project=project, **tab)
                counts['extra_tabs'] += 1

            project.versions.all().delete()
            for ver in parsed.get('versions', []):
                ProjectVersion.objects.create(project=project, **ver)
                counts['versions'] += 1

        about_counts = _seed_about_section()

        self.stdout.write(
            self.style.SUCCESS(
                f"Importação concluída: {counts['projects']} projetos, "
                f"{counts['sections']} seções, {counts['gallery']} imagens de galeria, "
                f"{counts['resources']} recursos técnicos, {counts['extra_tabs']} abas extras, "
                f"{counts['versions']} versões, {counts['team']} colaboradores, "
                f"{about_counts['skills']} habilidades, {about_counts['experiences']} experiências, "
                f"{about_counts['certificates']} certificados."
            )
        )

