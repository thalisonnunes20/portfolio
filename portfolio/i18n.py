SUPPORTED_LANGUAGES = ('pt', 'en')


def get_current_lang(request) -> str:
    """Obtém o idioma ativo da sessão ou cookie, com padrão 'pt'."""
    lang = request.session.get('site_lang') or request.COOKIES.get('site_lang') or 'pt'
    return 'en' if lang == 'en' else 'pt'


UI_STRINGS = {
    'pt': {
        'html_lang': 'pt-BR',
        'nav_home': 'Início',
        'nav_projects': 'Projetos',
        'nav_about': 'Sobre',
        'nav_contact': 'Contato',
        'my_projects': 'Meus Projetos',
        'search_placeholder': 'Pesquisar por nome, tecnologia ou categoria...',
        'clear_label': 'Limpar',
        'empty_title': 'Nenhum projeto encontrado',
        'empty_hint': 'Tente outro termo ou',
        'empty_reset': 'limpar a busca',
        'about_me': 'Sobre Mim',
        'learn_more': 'Saber Mais',
        'get_in_touch': 'Entre em Contato',
        'send_email': 'Enviar Email',
        'back_to_top': 'Voltar ao Topo',
        'back_to_portfolio': 'Voltar ao Portfólio',
        'popup_badge': 'Ambiente de testes',
        'close_label': 'Fechar',
        'description_heading': 'Descrição',
        'documentation_heading': 'Documentação',
        'external_link_label': 'Link para acessar o projeto:',
        'tab_github': 'Visualização GitHub',
        'tab_collaborators': 'Colaboradores',
        'tab_gallery': 'Galeria do Projeto',
        'tab_resources': 'Recursos Técnicos',
        'tab_versions': 'Versões',
        'github_project_title': 'Projeto no GitHub',
        'github_loading': 'Carregando informações do GitHub...',
        'github_open': 'Abrir no GitHub',
        'collaborators_title': 'Colaboradores do Projeto',
        'gallery_default_intro': 'Imagens e capturas de tela do projeto:',
        'resources_default_title': 'Recursos Técnicos do Projeto',
        'note_label': 'Nota:',
        'versions_title': 'Histórico de Versões',
        'versions_subtitle': 'Acompanhe a evolução do projeto ao longo do tempo.',
        'version_current': '✦ Atual',
        'version_visit': 'Visitar versão',
        'iframe_unavailable': 'Preview não disponível no iframe.',
        'iframe_fallback_hint': 'Use o botão abaixo para visitar a versão.',
        'view_profile': 'Ver perfil',
        'no_photo': 'Sem foto',
        'member_name_placeholder': 'Nome do Integrante',
        'member_role_placeholder': 'Cargo / Função',
        'member_loc_placeholder': 'Cidade, Estado',
        'about_subtitle': 'Profissional de TI · Infraestrutura · Automação · Desenvolvedor',
        'tag_infra': 'Infraestrutura',
        'tag_networks': 'Redes',
        'tag_security': 'Segurança',
        'tag_automation': 'Automação',
        'info_location_label': 'Localização:',
        'info_area_label': 'Área:',
        'info_area_value': 'Infra / Developer',
        'info_exp_label': 'Experiência:',
        'info_exp_value': '+5 anos',
        'info_edu_label': 'Formação:',
        'info_edu_value': 'Tecnólogo em TI',
        'info_dev_label': 'Desenvolvedor:',
        'info_dev_value': 'Front End',
        'who_am_i': 'Quem sou eu',
        'about_bio_1_prefix': 'Olá! Sou ',
        'about_bio_1_suffix': (
            ', profissional especializado em infraestrutura de TI com foco em virtualização, redes, storage '
            'e automação de ambientes. Atuo há mais de 5 anos na área, sempre buscando implementar soluções '
            'que sejam robustas, seguras e escaláveis.'
        ),
        'about_bio_2': (
            'Minha experiência abrange desde a administração de ambientes Proxmox com alta disponibilidade, '
            'configuração de redes corporativas e VPNs, até a automação de processos com scripts e ferramentas '
            'DevOps como Docker.'
        ),
        'about_bio_3': (
            'Sou apaixonado por tecnologia e pelo desafio constante de aprender novas ferramentas. Acredito que '
            'uma infraestrutura bem planejada é a base de qualquer operação de sucesso — e é exatamente isso que '
            'me motiva a ir além no dia a dia.'
        ),
        'skills_heading': 'Habilidades Técnicas',
        'skill_cat_virt': 'Virtualização & Cloud',
        'skill_cat_net': 'Redes & Segurança',
        'skill_cat_auto': 'Automação & SO',
        'skill_cat_storage': 'Storage & Backup',
        'exp_heading': 'Experiência Profissional',
        'exp_1_role': 'Analista de Sistemas',
        'exp_1_period': '2024 – Atual',
        'exp_1_desc': (
            'Responsável pela administração, manutenção e otimização de ambientes virtualizados utilizando '
            'Proxmox VE em cluster de alta disponibilidade, garantindo estabilidade, desempenho e continuidade '
            'dos serviços. Atuação na implementação de políticas de backup, monitoramento de infraestrutura e '
            'automação de deploys através de scripts. Experiência na criação, implantação e manutenção de '
            'sistemas web corporativos, incluindo soluções de gerenciamento como GLPI, além da configuração de '
            'servidores Linux, bancos de dados, proxy reverso e integração de serviços para ambientes de produção.'
        ),
        'exp_2_role': 'Técnico em Manutenção de Computadores',
        'exp_2_period': '2023 – 2024',
        'exp_2_desc': (
            'Responsável pela configuração, administração e manutenção de redes corporativas, atuando com switches '
            'gerenciáveis, segmentação de rede através de VLANs e implementação de políticas de roteamento para '
            'otimização do tráfego e aumento da segurança. Experiência na implantação e gerenciamento de VPNs '
            'site-to-site e acesso remoto, garantindo comunicação segura entre filiais, servidores e usuários '
            'externos. Atuação na administração de firewalls pfSense, incluindo criação de regras de acesso, NAT, '
            'balanceamento de carga, failover de links, controle de banda, monitoramento de tráfego e aplicação '
            'de políticas de segurança perimetral para proteção da infraestrutura contra acessos indevidos e ameaças externas.'
        ),
        'exp_3_role': 'Auxiliar Técnico',
        'exp_3_period': '2021 – 2023',
        'exp_3_desc': (
            'Atuação em suporte técnico de nível 1 e 2, realizando atendimento presencial e remoto a usuários '
            'internos para resolução de incidentes relacionados a hardware, software, rede e sistemas corporativos. '
            'Experiência na configuração, manutenção e troubleshooting de estações de trabalho Windows e Linux, '
            'impressoras, dispositivos de rede e periféricos. Administração básica de servidores Windows, incluindo '
            'gerenciamento de usuários, permissões, compartilhamentos de rede, serviços e políticas de acesso. '
            'Participação em rotinas de backup, monitoramento de serviços e manutenção preventiva da infraestrutura '
            'de TI, visando garantir disponibilidade e continuidade operacional.'
        ),
        'exp_4_role': 'Estágio',
        'exp_4_period': '2020 – 2021',
        'exp_4_desc': (
            'Atuação no atendimento e resolução de chamados de infraestrutura de TI, realizando diagnóstico e '
            'solução de problemas relacionados a redes, servidores, sistemas operacionais e dispositivos corporativos. '
            'Experiência na instalação, configuração e manutenção de servidores Windows e Linux, incluindo serviços '
            'de rede, permissões de acesso, compartilhamentos, monitoramento e suporte a aplicações internas.'
        ),
        'certs_heading': 'Formação & Certificados',
        'cert_badge': 'Certificado',
        'cert_nvidia_title': 'Certificado de Fundamentos em IA da Nvidia',
        'cert_proxmox_title': 'PVE / PBS / Debian / Truenas',
        'cert_pfsense_title': 'Firewall PfSense',
        'cert_relacao_title': 'Treinamentos Ético Comportamental',
        'cert_gestao_title': 'Gestão de Chamados e Atendimentos',
        'cert_estagio_title': 'Conclusão Estágio',
        'cert_protocolos_title': 'Protocolos, Compliance e Regulamentos',
        'certs_hint': 'Clique em qualquer card para ampliar a imagem. Use as setas ou o teclado para navegar.',
        'team_heading': 'Meu Time',
        'not_found_title': '404 | Página não encontrada',
        'not_found_heading': 'Página não encontrada',
        'not_found_text': 'Esta página não existe ou o site está em manutenção.',
        'not_found_btn': 'Voltar ao início',
        'js': {
            'cardLearnMore': 'Saber mais',
            'metaAllSuffix': 'projetos no portfólio',
            'metaNonePrefix': 'Nenhum resultado para',
            'metaFoundMiddle': 'de',
            'metaFoundSuffix': 'projetos encontrados',
            'loadErrorPrefix': 'Erro ao carregar projetos:',
            'ghConfigMissing': 'Configure seu usuário e repositório no painel de gerência',
            'ghVisit': 'Visitar GitHub',
            'ghNoDesc': 'Sem descrição disponível',
            'ghSize': 'Tamanho',
            'ghLastUpdate': 'Última atualização:',
            'ghViewPrefix': 'Ver',
            'ghRateLimit': 'Limite de requisições da API GitHub atingido. Tente novamente em alguns minutos.',
            'ghNotFoundSuffix': 'privado ou não encontrado.',
            'ghViewProfile': 'Ver perfil no GitHub',
            'teamAbout': 'Sobre',
            'teamSkills': 'Competências',
            'teamExp': 'Experiência',
        },
    },
    'en': {
        'html_lang': 'en',
        'nav_home': 'Home',
        'nav_projects': 'Projects',
        'nav_about': 'About',
        'nav_contact': 'Contact',
        'my_projects': 'My Projects',
        'search_placeholder': 'Search by name, technology, or category...',
        'clear_label': 'Clear',
        'empty_title': 'No projects found',
        'empty_hint': 'Try another term or',
        'empty_reset': 'clear search',
        'about_me': 'About Me',
        'learn_more': 'Learn More',
        'get_in_touch': 'Get in Touch',
        'send_email': 'Send Email',
        'back_to_top': 'Back to Top',
        'back_to_portfolio': 'Back to Portfolio',
        'popup_badge': 'Test environment',
        'close_label': 'Close',
        'description_heading': 'Description',
        'documentation_heading': 'Documentation',
        'external_link_label': 'Link to access the project:',
        'tab_github': 'GitHub Preview',
        'tab_collaborators': 'Collaborators',
        'tab_gallery': 'Project Gallery',
        'tab_resources': 'Technical Resources',
        'tab_versions': 'Versions',
        'github_project_title': 'GitHub Project',
        'github_loading': 'Loading GitHub repository info...',
        'github_open': 'Open on GitHub',
        'collaborators_title': 'Project Collaborators',
        'gallery_default_intro': 'Project screenshots and images:',
        'resources_default_title': 'Project Technical Resources',
        'note_label': 'Note:',
        'versions_title': 'Version History',
        'versions_subtitle': 'Follow the evolution of the project over time.',
        'version_current': '✦ Current',
        'version_visit': 'Visit version',
        'iframe_unavailable': 'Preview unavailable inside the iframe.',
        'iframe_fallback_hint': 'Use the button below to visit this version.',
        'view_profile': 'View profile',
        'no_photo': 'No photo',
        'member_name_placeholder': 'Member Name',
        'member_role_placeholder': 'Role / Position',
        'member_loc_placeholder': 'City, State',
        'about_subtitle': 'IT Professional · Infrastructure · Automation · Developer',
        'tag_infra': 'Infrastructure',
        'tag_networks': 'Networking',
        'tag_security': 'Security',
        'tag_automation': 'Automation',
        'info_location_label': 'Location:',
        'info_area_label': 'Field:',
        'info_area_value': 'Infra / Developer',
        'info_exp_label': 'Experience:',
        'info_exp_value': '+5 years',
        'info_edu_label': 'Education:',
        'info_edu_value': 'IT Technologist',
        'info_dev_label': 'Developer:',
        'info_dev_value': 'Front End',
        'who_am_i': 'Who I am',
        'about_bio_1_prefix': 'Hello! I am ',
        'about_bio_1_suffix': (
            ', an IT infrastructure specialist focused on virtualization, networking, storage, '
            'and environment automation. With over 5 years of experience, I build robust, secure, '
            'and scalable solutions.'
        ),
        'about_bio_2': (
            'My experience spans high-availability Proxmox clusters, corporate network architecture '
            'and VPNs, all the way to process automation with scripts and DevOps tools such as Docker.'
        ),
        'about_bio_3': (
            'I am passionate about technology and continuously learning new tools. I believe a well-planned '
            'infrastructure is the foundation of every successful operation — and that drives me to go further every day.'
        ),
        'skills_heading': 'Technical Skills',
        'skill_cat_virt': 'Virtualization & Cloud',
        'skill_cat_net': 'Networking & Security',
        'skill_cat_auto': 'Automation & OS',
        'skill_cat_storage': 'Storage & Backup',
        'exp_heading': 'Professional Experience',
        'exp_1_role': 'Systems Analyst',
        'exp_1_period': '2024 – Present',
        'exp_1_desc': (
            'Responsible for administering, maintaining, and optimizing virtualized environments using '
            'Proxmox VE in high-availability clusters, ensuring stability, performance, and service continuity. '
            'Experienced in backup policies, infrastructure monitoring, script-based deployment automation, '
            'corporate web systems such as GLPI, Linux servers, databases, reverse proxies, and production service integration.'
        ),
        'exp_2_role': 'Computer Maintenance Technician',
        'exp_2_period': '2023 – 2024',
        'exp_2_desc': (
            'Configured and maintained corporate networks with managed switches, VLAN segmentation, and routing '
            'policies. Implemented site-to-site and remote-access VPNs and managed pfSense firewalls including '
            'access rules, NAT, load balancing, link failover, traffic shaping, and perimeter security.'
        ),
        'exp_3_role': 'Technical Assistant',
        'exp_3_period': '2021 – 2023',
        'exp_3_desc': (
            'Provided L1/L2 technical support on-site and remotely across hardware, software, networking, '
            'and corporate systems. Maintained Windows and Linux workstations, Windows Server users/permissions/shares, '
            'backup routines, service monitoring, and hardware inventory.'
        ),
        'exp_4_role': 'IT Intern',
        'exp_4_period': '2020 – 2021',
        'exp_4_desc': (
            'Handled IT infrastructure support tickets, troubleshooting network, server, OS, and corporate device issues. '
            'Assisted with Windows/Linux server setup, network equipment maintenance, and end-user support.'
        ),
        'certs_heading': 'Education & Certificates',
        'cert_badge': 'Certificate',
        'cert_nvidia_title': 'Nvidia AI Fundamentals Certificate',
        'cert_proxmox_title': 'PVE / PBS / Debian / TrueNAS',
        'cert_pfsense_title': 'pfSense Firewall',
        'cert_relacao_title': 'Ethics & Behavioral Training',
        'cert_gestao_title': 'Ticket & Support Management',
        'cert_estagio_title': 'Internship Completion',
        'cert_protocolos_title': 'Protocols, Compliance & Regulations',
        'certs_hint': 'Click any card to enlarge the image. Use arrows or keyboard to navigate.',
        'team_heading': 'My Team',
        'not_found_title': '404 | Page not found',
        'not_found_heading': 'Page not found',
        'not_found_text': 'This page does not exist or the site is under maintenance.',
        'not_found_btn': 'Back to home',
        'js': {
            'cardLearnMore': 'Learn more',
            'metaAllSuffix': 'projects in portfolio',
            'metaNonePrefix': 'No results for',
            'metaFoundMiddle': 'of',
            'metaFoundSuffix': 'projects found',
            'loadErrorPrefix': 'Error loading projects:',
            'ghConfigMissing': 'Configure your GitHub user and repository in the management panel',
            'ghVisit': 'Visit GitHub',
            'ghNoDesc': 'No description available',
            'ghSize': 'Size',
            'ghLastUpdate': 'Last updated:',
            'ghViewPrefix': 'View',
            'ghRateLimit': 'GitHub API rate limit reached. Please try again in a few minutes.',
            'ghNotFoundSuffix': 'is private or was not found.',
            'ghViewProfile': 'View GitHub profile',
            'teamAbout': 'About',
            'teamSkills': 'Skills',
            'teamExp': 'Experience',
        },
    },
}

