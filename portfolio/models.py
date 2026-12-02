from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse

RESERVED_SLUGS = frozenset({
    'admin',
    'gerencia',
    'idioma',
    'static',
    'media',
    'sobremim',
    'sistemasolar',
    'versoes',
    'projects',
    'api',
    'favicon',
})


def _split_csv(value: str) -> list[str]:
    """Divide uma string separada por vírgulas em uma lista limpa."""
    if not value:
        return []
    return [item.strip() for item in value.split(',') if item.strip()]


def _parse_bullet_lines(text: str) -> list[dict[str, str]]:
    """Converte linhas de texto em itens estruturados com rótulo opcional antes de ':'."""
    items: list[dict[str, str]] = []
    if not text:
        return items
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if ':' in line:
            prefix, rest = line.split(':', 1)
            if prefix.strip() and len(prefix.strip()) <= 60 and rest.strip():
                items.append({'label': prefix.strip(), 'text': rest.strip()})
                continue
        items.append({'label': '', 'text': line})
    return items


def _validate_root_slug(slug: str, conflicting_model: type[models.Model], conflict_label: str) -> None:
    """Impede uso de slugs reservados ou duplicados entre Projetos e Páginas na raiz."""
    if not slug:
        return
    normalized = slug.strip().lower()
    if normalized in RESERVED_SLUGS:
        raise ValidationError({'slug': f'O slug "{slug}" é reservado pelo sistema.'})
    if conflicting_model.objects.filter(slug=slug).exists():
        raise ValidationError({'slug': f'Já existe {conflict_label} utilizando a URL "/{slug}/".'})


class LocalizedMixin:
    """Resolve automaticamente o campo *_en quando o idioma ativo for 'en', com fallback para PT-BR."""

    def tr(self, field_name: str, lang: str = 'pt') -> str:
        if lang == 'en':
            en_value = getattr(self, f'{field_name}_en', '')
            if en_value:
                return en_value
        return getattr(self, field_name, '')


class SiteConfig(LocalizedMixin, models.Model):
    """Configurações gerais exibidas na página inicial e rodapé do portfólio."""

    titulo_site = models.CharField('Título do site', max_length=150, default='Portfólio | Thalison Nunes')
    titulo_site_en = models.CharField(
        'Título do site (EN)',
        max_length=150,
        blank=True,
        default='Portfolio | Thalison Nunes',
    )
    nome = models.CharField('Nome no destaque', max_length=120, default='Thalison Nunes')
    subtitulo_hero = models.TextField(
        'Subtítulo do destaque',
        default='Especialista em Infraestrutura de TI, Virtualização e Automação com foco em soluções escaláveis e seguras.',
    )
    subtitulo_hero_en = models.TextField(
        'Subtítulo do destaque (EN)',
        blank=True,
        default='IT Infrastructure, Virtualization, and Automation Specialist focused on scalable and secure solutions.',
    )
    github_url = models.URLField('URL do GitHub', blank=True, default='https://github.com/thalisonnunes20')
    linkedin_url = models.URLField(
        'URL do LinkedIn',
        blank=True,
        default='https://www.linkedin.com/in/thalison-nunes-687492181/',
    )
    email = models.EmailField('E-mail de contato', blank=True, default='nunesthalison77@gmail.com')
    projetos_intro = models.TextField(
        'Introdução da seção Projetos',
        default=(
            'Explore abaixo alguns dos projetos de infraestrutura que desenvolvi e implementei. '
            'Cada solução foi projetada para atender necessidades específicas de performance, segurança e escalabilidade.'
        ),
    )
    projetos_intro_en = models.TextField(
        'Introdução da seção Projetos (EN)',
        blank=True,
        default=(
            'Explore some of the infrastructure and software projects I have designed and implemented. '
            'Each solution was built for performance, security, and scalability.'
        ),
    )
    sobre_resumo = models.TextField(
        'Resumo da seção Sobre Mim',
        default=(
            'Profissional especializado em infraestrutura de TI com experiência em virtualização, redes, '
            'storage e automação. Focado em implementar soluções robustas, seguras e escaláveis que atendam '
            'às necessidades de negócios com máxima eficiência e disponibilidade.'
        ),
    )
    sobre_resumo_en = models.TextField(
        'Resumo da seção Sobre Mim (EN)',
        blank=True,
        default=(
            'IT infrastructure specialist experienced in virtualization, networking, storage, and automation. '
            'Focused on building robust, secure, and scalable solutions with high availability.'
        ),
    )
    contato_texto = models.CharField(
        'Texto da seção Contato',
        max_length=255,
        default='Interessado em colaborar ou tem alguma pergunta?',
    )
    contato_texto_en = models.CharField(
        'Texto da seção Contato (EN)',
        max_length=255,
        blank=True,
        default='Interested in collaborating or have a question?',
    )
    footer_texto = models.CharField(
        'Texto principal do rodapé',
        max_length=255,
        default='© 2026 - Thalison Nunes. Todos os direitos reservados.',
    )
    footer_texto_en = models.CharField(
        'Texto principal do rodapé (EN)',
        max_length=255,
        blank=True,
        default='© 2026 - Thalison Nunes. All rights reserved.',
    )
    footer_subtexto = models.CharField(
        'Subtexto do rodapé',
        max_length=255,
        blank=True,
        default='Desenvolvido por Thalison Nunes',
    )
    footer_subtexto_en = models.CharField(
        'Subtexto do rodapé (EN)',
        max_length=255,
        blank=True,
        default='Developed by Thalison Nunes',
    )
    mostrar_popup_teste = models.BooleanField('Mostrar popup de ambiente de testes', default=False)
    popup_titulo = models.CharField(
        'Título do popup',
        max_length=150,
        blank=True,
        default='Você está em uma versão de testes',
    )
    popup_titulo_en = models.CharField(
        'Título do popup (EN)',
        max_length=150,
        blank=True,
        default='You are viewing a test environment',
    )
    popup_mensagem = models.TextField(
        'Mensagem do popup',
        blank=True,
        default=(
            'Esta página pode conter elementos experimentais e está sujeita a alterações. '
            'O portfólio oficial e em produção está disponível em:'
        ),
    )
    popup_mensagem_en = models.TextField(
        'Mensagem do popup (EN)',
        blank=True,
        default=(
            'This page may contain experimental elements and is subject to changes. '
            'The official production portfolio is available at:'
        ),
    )
    popup_url = models.URLField('URL do popup', blank=True, default='https://tsnunes.com.br')
    popup_url_label = models.CharField('Rótulo do link do popup', max_length=120, blank=True, default='tsnunes.com.br')

    class Meta:
        verbose_name = 'Configuração do Site'
        verbose_name_plural = 'Configurações do Site'

    def __str__(self) -> str:
        return self.titulo_site

    @classmethod
    def get_solo(cls) -> 'SiteConfig':
        """Retorna a configuração única do site, criando o registro padrão se ainda não existir."""
        config = cls.objects.first()
        if config is None:
            config = cls.objects.create()
        return config


class TeamMember(LocalizedMixin, models.Model):
    """Colaborador exibido em 'Meu Time' no Sobre Mim e vinculável a projetos."""

    nome = models.CharField('Nome', max_length=150)
    cargo = models.CharField('Cargo / Função', max_length=150)
    cargo_en = models.CharField('Cargo / Função (EN)', max_length=150, blank=True)
    foto = models.ImageField('Foto', upload_to='team/', blank=True)
    localizacao = models.CharField('Localização', max_length=120, blank=True)
    github_url = models.URLField('URL do GitHub', blank=True)
    linkedin_url = models.URLField('URL do LinkedIn', blank=True)
    portfolio_url = models.URLField('URL do Portfólio / Site', blank=True)
    descricao_curta = models.CharField('Descrição curta (card)', max_length=300, blank=True)
    descricao_curta_en = models.CharField('Descrição curta (card - EN)', max_length=300, blank=True)
    bio = models.TextField('Sobre / Biografia', blank=True)
    bio_en = models.TextField('Sobre / Biografia (EN)', blank=True)
    competencias = models.CharField(
        'Competências',
        max_length=500,
        blank=True,
        help_text='Competências separadas por vírgula',
    )
    competencias_en = models.CharField(
        'Competências (EN)',
        max_length=500,
        blank=True,
        help_text='Skills separated by commas (optional)',
    )
    mostrar_em_sobremim = models.BooleanField("Exibir em 'Meu Time' no Sobre Mim", default=True)
    ativo = models.BooleanField('Ativo', default=True)
    ordem = models.PositiveIntegerField('Ordem de exibição', default=0)
    criado_em = models.DateTimeField('Criado em', auto_now_add=True)
    atualizado_em = models.DateTimeField('Atualizado em', auto_now=True)

    class Meta:
        ordering = ['ordem', 'nome']
        verbose_name = 'Colaborador'
        verbose_name_plural = 'Colaboradores'

    def __str__(self) -> str:
        return self.nome

    def get_competencias_list(self, lang: str = 'pt') -> list[str]:
        return _split_csv(self.tr('competencias', lang))

    def to_modal_dict(self, lang: str = 'pt') -> dict:
        """Serializa os dados do colaborador no idioma ativo para o modal JS de perfil."""
        return {
            'id': self.pk,
            'name': self.nome,
            'role': self.tr('cargo', lang),
            'photo': self.foto.url if self.foto else '',
            'location': self.localizacao,
            'github': self.github_url,
            'linkedin': self.linkedin_url,
            'portfolio': self.portfolio_url,
            'shortDesc': self.tr('descricao_curta', lang),
            'bio': self.tr('bio', lang),
            'skills': self.get_competencias_list(lang),
            'exp': [
                {
                    'cargo': exp.tr('cargo', lang),
                    'empresa': exp.empresa,
                    'periodo': exp.tr('periodo', lang),
                    'desc': exp.tr('descricao', lang),
                }
                for exp in self.experiencias.all()
            ],
        }


class TeamMemberExperience(LocalizedMixin, models.Model):
    """Experiência profissional exibida no modal de perfil do colaborador."""

    member = models.ForeignKey(
        TeamMember,
        on_delete=models.CASCADE,
        related_name='experiencias',
        verbose_name='Colaborador',
    )
    cargo = models.CharField('Cargo', max_length=150)
    cargo_en = models.CharField('Cargo (EN)', max_length=150, blank=True)
    empresa = models.CharField('Empresa', max_length=150)
    periodo = models.CharField('Período', max_length=80)
    periodo_en = models.CharField('Período (EN)', max_length=80, blank=True)
    descricao = models.TextField('Descrição')
    descricao_en = models.TextField('Descrição (EN)', blank=True)
    ordem = models.PositiveIntegerField('Ordem', default=0)

    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Experiência do Colaborador'
        verbose_name_plural = 'Experiências do Colaborador'

    def __str__(self) -> str:
        return f'{self.cargo} — {self.empresa}'


class Project(LocalizedMixin, models.Model):
    """Projeto exibido na Home e acessível diretamente via /<slug>/."""

    nome = models.CharField('Nome', max_length=150)
    nome_en = models.CharField('Nome (EN)', max_length=150, blank=True)
    slug = models.SlugField(
        'Slug (URL direta)',
        max_length=150,
        unique=True,
        help_text='URL direta na raiz do site, ex: proxmox -> /proxmox/',
    )
    subtitulo = models.CharField('Subtítulo do cabeçalho', max_length=255, blank=True)
    subtitulo_en = models.CharField('Subtítulo do cabeçalho (EN)', max_length=255, blank=True)
    descricao_card = models.TextField('Descrição no card (Home)')
    descricao_card_en = models.TextField('Descrição no card (Home - EN)', blank=True)
    descricao_intro = models.TextField('Introdução na página do projeto', blank=True)
    descricao_intro_en = models.TextField('Introdução na página do projeto (EN)', blank=True)
    imagem = models.ImageField('Imagem principal', upload_to='projects/', blank=True)
    imagem_alt = models.CharField('Texto alternativo da imagem', max_length=150, blank=True)
    tags_card = models.CharField(
        'Tags do card (Home)',
        max_length=300,
        blank=True,
        help_text='Tags separadas por vírgula para o card da Home e busca',
    )
    tags_card_en = models.CharField(
        'Tags do card (Home - EN)',
        max_length=300,
        blank=True,
        help_text='Comma-separated tags in English (optional)',
    )
    badges_descricao = models.CharField(
        'Badges da descrição',
        max_length=500,
        blank=True,
        help_text='Badges separadas por vírgula exibidas abaixo da descrição detalhada',
    )
    badges_descricao_en = models.CharField(
        'Badges da descrição (EN)',
        max_length=500,
        blank=True,
        help_text='Comma-separated badges in English (optional)',
    )
    mostrar_destaque = models.BooleanField(
        'Habilitar mensagem de destaque',
        default=False,
        help_text='Exibe a caixa de destaque no topo da descrição (estilo Contribuição Open Source).',
    )
    destaque_titulo = models.CharField(
        'Título do destaque',
        max_length=120,
        blank=True,
        help_text='Ex.: Contribuição Open Source',
    )
    destaque_titulo_en = models.CharField('Título do destaque (EN)', max_length=120, blank=True)
    destaque_texto = models.TextField('Texto do destaque', blank=True)
    destaque_texto_en = models.TextField('Texto do destaque (EN)', blank=True)
    destaque_icone = models.CharField(
        'Ícone do destaque (FontAwesome)',
        max_length=60,
        blank=True,
        default='fas fa-star',
    )
    mostrar_link_externo = models.BooleanField(
        'Habilitar link do projeto',
        default=False,
        help_text='Exibe o botão "Link para acessar o projeto" (estilo MCArchive).',
    )
    link_externo = models.URLField(
        'Link externo do projeto',
        blank=True,
        help_text='Ex.: https://warmon.com.br',
    )
    link_externo_texto = models.CharField(
        'Texto do botão de link',
        max_length=100,
        blank=True,
        help_text='Ex.: Warmon ou Acessar projeto',
    )
    link_externo_texto_en = models.CharField('Texto do botão de link (EN)', max_length=100, blank=True)
    link_externo_icone = models.CharField(
        'Ícone do link (FontAwesome)',
        max_length=60,
        blank=True,
        default='fas fa-external-link-alt',
        help_text='Ex.: fas fa-gamepad ou fas fa-globe',
    )
    colaboradores = models.ManyToManyField(
        TeamMember,
        blank=True,
        related_name='projects',
        verbose_name='Colaboradores',
    )
    github_usuario = models.CharField('Usuário/Org GitHub', max_length=100, blank=True)
    github_repositorio = models.CharField('Repositório GitHub', max_length=150, blank=True)
    mostrar_aba_github = models.BooleanField('Exibir aba GitHub', default=True)
    galeria_intro = models.CharField('Texto introdutório da galeria', max_length=255, blank=True)
    galeria_intro_en = models.CharField('Texto introdutório da galeria (EN)', max_length=255, blank=True)
    recursos_titulo = models.CharField('Título da aba Recursos Técnicos', max_length=200, blank=True)
    recursos_titulo_en = models.CharField('Título da aba Recursos Técnicos (EN)', max_length=200, blank=True)
    badges_recursos = models.CharField(
        'Badges de Recursos Técnicos',
        max_length=500,
        blank=True,
        help_text='Badges separadas por vírgula exibidas na aba Recursos Técnicos',
    )
    badges_recursos_en = models.CharField('Badges de Recursos Técnicos (EN)', max_length=500, blank=True)
    nota_tecnica = models.TextField('Nota técnica', blank=True)
    nota_tecnica_en = models.TextField('Nota técnica (EN)', blank=True)
    ordem = models.PositiveIntegerField('Ordem de exibição', default=0)
    publicado = models.BooleanField('Publicado', default=True)
    destaque_home = models.BooleanField('Exibir na Home', default=True)
    criado_em = models.DateTimeField('Criado em', auto_now_add=True)
    atualizado_em = models.DateTimeField('Atualizado em', auto_now=True)

    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Projeto'
        verbose_name_plural = 'Projetos'

    def __str__(self) -> str:
        return self.nome

    def clean(self) -> None:
        super().clean()
        _validate_root_slug(self.slug, CustomPage, 'uma Página')

    def get_absolute_url(self) -> str:
        return reverse('portfolio:slug_detail', kwargs={'slug': self.slug})

    def get_tags_card_list(self, lang: str = 'pt') -> list[str]:
        return _split_csv(self.tr('tags_card', lang))

    def get_badges_descricao_list(self, lang: str = 'pt') -> list[str]:
        return _split_csv(self.tr('badges_descricao', lang))

    def get_badges_recursos_list(self, lang: str = 'pt') -> list[str]:
        return _split_csv(self.tr('badges_recursos', lang))

    def get_intro(self, lang: str = 'pt') -> str:
        if lang == 'en':
            return self.descricao_intro_en or self.descricao_card_en or self.descricao_intro or self.descricao_card
        return self.descricao_intro or self.descricao_card


class ProjectSection(LocalizedMixin, models.Model):
    """Bloco de descrição detalhada (título + lista de tópicos) de um projeto."""

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='sections', verbose_name='Projeto')
    titulo = models.CharField('Título da seção', max_length=200)
    titulo_en = models.CharField('Título da seção (EN)', max_length=200, blank=True)
    itens = models.TextField('Itens (um por linha)')
    itens_en = models.TextField('Itens em Inglês (um por linha)', blank=True)
    ordem = models.PositiveIntegerField('Ordem', default=0)

    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Seção da Descrição'
        verbose_name_plural = 'Seções da Descrição'

    def __str__(self) -> str:
        return self.titulo

    def get_itens_list(self, lang: str = 'pt') -> list[dict[str, str]]:
        return _parse_bullet_lines(self.tr('itens', lang))


class ProjectGalleryImage(LocalizedMixin, models.Model):
    """Imagem da aba Galeria do projeto com legenda e lightbox."""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='gallery_images',
        verbose_name='Projeto',
    )
    imagem = models.ImageField('Imagem', upload_to='projects/gallery/')
    alt = models.CharField('Texto alternativo', max_length=150, blank=True)
    alt_en = models.CharField('Texto alternativo (EN)', max_length=150, blank=True)
    titulo = models.CharField('Título', max_length=150, blank=True)
    titulo_en = models.CharField('Título (EN)', max_length=150, blank=True)
    descricao = models.CharField('Descrição', max_length=300, blank=True)
    descricao_en = models.CharField('Descrição (EN)', max_length=300, blank=True)
    ordem = models.PositiveIntegerField('Ordem', default=0)

    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Imagem da Galeria'
        verbose_name_plural = 'Imagens da Galeria'

    def __str__(self) -> str:
        return self.titulo or self.alt or f'Imagem #{self.pk}'


class ProjectTechResource(LocalizedMixin, models.Model):
    """Item técnico exibido na aba Recursos Técnicos de um projeto."""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='tech_resources',
        verbose_name='Projeto',
    )
    rotulo = models.CharField('Rótulo', max_length=120)
    rotulo_en = models.CharField('Rótulo (EN)', max_length=120, blank=True)
    valor = models.CharField('Valor', max_length=400)
    valor_en = models.CharField('Valor (EN)', max_length=400, blank=True)
    ordem = models.PositiveIntegerField('Ordem', default=0)

    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Recurso Técnico'
        verbose_name_plural = 'Recursos Técnicos'

    def __str__(self) -> str:
        return f'{self.rotulo}: {self.valor}'


class ProjectExtraTab(LocalizedMixin, models.Model):
    """Aba de documentação adicional (ex.: Configurações no Windows Server 2025)."""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='extra_tabs',
        verbose_name='Projeto',
    )
    slug_aba = models.SlugField('Identificador da aba', max_length=60)
    titulo_aba = models.CharField('Título do botão da aba', max_length=100)
    titulo_aba_en = models.CharField('Título do botão da aba (EN)', max_length=100, blank=True)
    titulo_conteudo = models.CharField('Título interno', max_length=200, blank=True)
    titulo_conteudo_en = models.CharField('Título interno (EN)', max_length=200, blank=True)
    itens = models.TextField('Itens (um por linha)', blank=True)
    itens_en = models.TextField('Itens em Inglês (um por linha)', blank=True)
    badges = models.CharField('Badges (separadas por vírgula)', max_length=500, blank=True)
    badges_en = models.CharField('Badges (EN)', max_length=500, blank=True)
    ordem = models.PositiveIntegerField('Ordem', default=0)

    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Aba Extra'
        verbose_name_plural = 'Abas Extras'

    def __str__(self) -> str:
        return self.titulo_aba

    def get_itens_list(self, lang: str = 'pt') -> list[dict[str, str]]:
        return _parse_bullet_lines(self.tr('itens', lang))

    def get_badges_list(self, lang: str = 'pt') -> list[str]:
        return _split_csv(self.tr('badges', lang))


class ProjectVersion(LocalizedMixin, models.Model):
    """Histórico de versões exibido na aba Versões (ex.: página do próprio Portfólio)."""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='versions',
        verbose_name='Projeto',
    )
    tag = models.CharField('Versão', max_length=40)
    data = models.CharField('Ano / Data', max_length=40, blank=True)
    titulo = models.CharField('Título', max_length=150)
    titulo_en = models.CharField('Título (EN)', max_length=150, blank=True)
    descricao = models.TextField('Descrição', blank=True)
    descricao_en = models.TextField('Descrição (EN)', blank=True)
    badges = models.CharField('Badges (separadas por vírgula)', max_length=400, blank=True)
    is_atual = models.BooleanField('Versão atual', default=False)
    pasta_local = models.SlugField(
        'Pasta local (legacy_versions/)',
        max_length=80,
        blank=True,
        help_text='Ex.: v1 ou v2 — exibe /versoes/<pasta>/ no iframe e no botão sem precisar de site externo',
    )
    preview_url = models.URLField('URL de preview / link externo', blank=True)
    preview_label = models.CharField('Domínio exibido no preview', max_length=120, blank=True)
    link_texto = models.CharField('Texto do botão', max_length=100, blank=True)
    link_texto_en = models.CharField('Texto do botão (EN)', max_length=100, blank=True)
    ordem = models.PositiveIntegerField('Ordem', default=0)

    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Versão do Projeto'
        verbose_name_plural = 'Versões do Projeto'

    def __str__(self) -> str:
        return f'{self.tag} — {self.titulo}'

    def get_badges_list(self) -> list[str]:
        return _split_csv(self.badges)

    def get_target_url(self) -> str:
        """Prioriza a pasta local /versoes/<pasta>/ quando configurada, senão usa preview_url."""
        if self.pasta_local:
            return f'/versoes/{self.pasta_local}/'
        return self.preview_url

    def get_display_label(self) -> str:
        return self.preview_label or self.get_target_url()


class CustomPage(LocalizedMixin, models.Model):
    """Página personalizada gerenciada no Admin e aberta diretamente na raiz (/<slug>/)."""

    titulo = models.CharField('Título', max_length=150)
    titulo_en = models.CharField('Título (EN)', max_length=150, blank=True)
    slug = models.SlugField(
        'Slug (URL direta)',
        max_length=150,
        unique=True,
        help_text='URL direta na raiz do site, ex: homelab -> /homelab/',
    )
    subtitulo = models.CharField('Subtítulo', max_length=255, blank=True)
    subtitulo_en = models.CharField('Subtítulo (EN)', max_length=255, blank=True)
    imagem = models.ImageField('Imagem de destaque', upload_to='pages/', blank=True)
    conteudo = models.TextField(
        'Conteúdo da página',
        help_text='Conteúdo da página (separe parágrafos com uma linha em branco)',
    )
    conteudo_en = models.TextField(
        'Conteúdo da página (EN)',
        blank=True,
        help_text='Page content in English (separate paragraphs with a blank line)',
    )
    mostrar_no_menu = models.BooleanField('Exibir no menu da Home', default=False)
    ordem_menu = models.PositiveIntegerField('Ordem no menu', default=0)
    publicada = models.BooleanField('Publicada', default=True)
    criado_em = models.DateTimeField('Criado em', auto_now_add=True)
    atualizado_em = models.DateTimeField('Atualizado em', auto_now=True)

    class Meta:
        ordering = ['ordem_menu', 'titulo']
        verbose_name = 'Página'
        verbose_name_plural = 'Páginas'

    def __str__(self) -> str:
        return self.titulo

    def clean(self) -> None:
        super().clean()
        _validate_root_slug(self.slug, Project, 'um Projeto')

    def get_absolute_url(self) -> str:
        return reverse('portfolio:slug_detail', kwargs={'slug': self.slug})

    def get_paragraphs(self, lang: str = 'pt') -> list[str]:
        """Divide o texto do conteúdo em parágrafos não vazios no idioma ativo."""
        normalized = self.tr('conteudo', lang).replace('\r\n', '\n').strip()
        if not normalized:
            return []
        return [block.strip() for block in normalized.split('\n\n') if block.strip()]


class AboutProfile(LocalizedMixin, models.Model):
    """Perfil principal exibido na página /sobremim/."""

    titulo = models.CharField('Título da página', max_length=120, default='Sobre Mim')
    titulo_en = models.CharField('Título da página (EN)', max_length=120, blank=True, default='About Me')
    subtitulo = models.CharField(
        'Subtítulo do cabeçalho',
        max_length=255,
        default='Profissional de TI · Infraestrutura · Automação · Desenvolvedor',
    )
    subtitulo_en = models.CharField(
        'Subtítulo do cabeçalho (EN)',
        max_length=255,
        blank=True,
        default='IT Professional · Infrastructure · Automation · Developer',
    )
    foto = models.ImageField('Foto de perfil', upload_to='about/', blank=True)
    bio = models.TextField(
        'Texto "Quem sou eu"',
        blank=True,
        help_text='Separe os parágrafos com uma linha em branco.',
    )
    bio_en = models.TextField(
        'Texto "Quem sou eu" (EN)',
        blank=True,
        help_text='Separate paragraphs with a blank line.',
    )

    class Meta:
        verbose_name = 'Sobre Mim (Perfil)'
        verbose_name_plural = 'Sobre Mim (Perfil)'

    def __str__(self) -> str:
        return self.titulo

    @classmethod
    def get_solo(cls) -> 'AboutProfile':
        """Retorna o perfil único do Sobre Mim, criando o registro padrão se não existir."""
        profile = cls.objects.first()
        if profile is None:
            profile = cls.objects.create()
        return profile

    def get_bio_paragraphs(self, lang: str = 'pt') -> list[str]:
        normalized = self.tr('bio', lang).replace('\r\n', '\n').strip()
        if not normalized:
            return []
        return [block.strip() for block in normalized.split('\n\n') if block.strip()]


class AboutHeaderTag(LocalizedMixin, models.Model):
    """Tag exibida abaixo do subtítulo no cabeçalho de /sobremim/."""

    profile = models.ForeignKey(
        AboutProfile,
        on_delete=models.CASCADE,
        related_name='header_tags',
        verbose_name='Perfil',
    )
    texto = models.CharField('Texto', max_length=80)
    texto_en = models.CharField('Texto (EN)', max_length=80, blank=True)
    icone = models.CharField('Ícone (FontAwesome)', max_length=60, default='fas fa-server')
    ordem = models.PositiveIntegerField('Ordem', default=0)

    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Tag do Cabeçalho'
        verbose_name_plural = 'Tags do Cabeçalho'

    def __str__(self) -> str:
        return self.texto


class AboutInfoItem(LocalizedMixin, models.Model):
    """Item do card lateral de informações rápidas (Localização, Área, Experiência, etc.)."""

    profile = models.ForeignKey(
        AboutProfile,
        on_delete=models.CASCADE,
        related_name='info_items',
        verbose_name='Perfil',
    )
    rotulo = models.CharField('Rótulo', max_length=80)
    rotulo_en = models.CharField('Rótulo (EN)', max_length=80, blank=True)
    valor = models.CharField('Valor', max_length=160)
    valor_en = models.CharField('Valor (EN)', max_length=160, blank=True)
    icone = models.CharField('Ícone (FontAwesome)', max_length=60, default='fas fa-info-circle')
    ordem = models.PositiveIntegerField('Ordem', default=0)

    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Informação Rápida'
        verbose_name_plural = 'Informações Rápidas'

    def __str__(self) -> str:
        return f'{self.rotulo}: {self.valor}'


class SkillCategory(LocalizedMixin, models.Model):
    """Categoria de habilidades técnicas exibida em /sobremim/."""

    nome = models.CharField('Nome da categoria', max_length=120)
    nome_en = models.CharField('Nome da categoria (EN)', max_length=120, blank=True)
    icone = models.CharField('Ícone (FontAwesome)', max_length=60, default='fas fa-layer-group')
    ordem = models.PositiveIntegerField('Ordem', default=0)
    ativo = models.BooleanField('Ativo', default=True)

    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Categoria de Habilidade'
        verbose_name_plural = 'Sobre Mim — Habilidades'

    def __str__(self) -> str:
        return self.nome


class Skill(LocalizedMixin, models.Model):
    """Habilidade individual com barra de porcentagem dentro de uma categoria."""

    category = models.ForeignKey(
        SkillCategory,
        on_delete=models.CASCADE,
        related_name='skills',
        verbose_name='Categoria',
    )
    nome = models.CharField('Habilidade', max_length=120)
    nome_en = models.CharField('Habilidade (EN)', max_length=120, blank=True)
    nivel = models.PositiveSmallIntegerField(
        'Nível (%)',
        default=80,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    ordem = models.PositiveIntegerField('Ordem', default=0)

    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Habilidade'
        verbose_name_plural = 'Habilidades'

    def __str__(self) -> str:
        return f'{self.nome} ({self.nivel}%)'


class AboutExperience(LocalizedMixin, models.Model):
    """Item da linha do tempo de Experiência Profissional em /sobremim/."""

    cargo = models.CharField('Cargo', max_length=150)
    cargo_en = models.CharField('Cargo (EN)', max_length=150, blank=True)
    empresa = models.CharField('Empresa', max_length=150)
    periodo = models.CharField('Período', max_length=80)
    periodo_en = models.CharField('Período (EN)', max_length=80, blank=True)
    descricao = models.TextField('Descrição')
    descricao_en = models.TextField('Descrição (EN)', blank=True)
    tags = models.CharField('Tags (separadas por vírgula)', max_length=300, blank=True)
    tags_en = models.CharField('Tags (EN - opcional)', max_length=300, blank=True)
    ordem = models.PositiveIntegerField('Ordem', default=0)
    ativo = models.BooleanField('Ativo', default=True)

    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Experiência Profissional'
        verbose_name_plural = 'Sobre Mim — Experiências'

    def __str__(self) -> str:
        return f'{self.cargo} — {self.empresa}'

    def get_tags_list(self, lang: str = 'pt') -> list[str]:
        return _split_csv(self.tr('tags', lang))


class Certificate(LocalizedMixin, models.Model):
    """Formação ou Certificado exibido na grade com lightbox em /sobremim/."""

    titulo = models.CharField('Título', max_length=180)
    titulo_en = models.CharField('Título (EN)', max_length=180, blank=True)
    tipo = models.CharField('Tipo / Badge', max_length=60, default='Certificado')
    tipo_en = models.CharField('Tipo / Badge (EN)', max_length=60, blank=True, default='Certificate')
    instituicao = models.CharField('Instituição', max_length=120)
    ano = models.CharField('Ano', max_length=20)
    icone = models.CharField('Ícone principal (FontAwesome)', max_length=60, default='fas fa-certificate')
    instituicao_icone = models.CharField('Ícone da instituição (FontAwesome)', max_length=60, default='fas fa-medal')
    imagem = models.ImageField('Imagem do certificado', upload_to='certs/', blank=True)
    legenda = models.CharField('Legenda do modal (lightbox)', max_length=255, blank=True)
    legenda_en = models.CharField('Legenda do modal (EN)', max_length=255, blank=True)
    ordem = models.PositiveIntegerField('Ordem', default=0)
    ativo = models.BooleanField('Ativo', default=True)

    class Meta:
        ordering = ['ordem', 'id']
        verbose_name = 'Formação / Certificado'
        verbose_name_plural = 'Sobre Mim — Certificados'

    def __str__(self) -> str:
        return self.titulo
