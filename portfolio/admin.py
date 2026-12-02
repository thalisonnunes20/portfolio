from django.contrib import admin
from django.utils.html import format_html

from .models import (
    AboutExperience,
    AboutHeaderTag,
    AboutInfoItem,
    AboutProfile,
    Certificate,
    CustomPage,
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

admin.site.site_header = 'Portfólio | Gerência'
admin.site.site_title = 'Gerência do Portfólio'
admin.site.index_title = 'Painel de Gerenciamento'


@admin.register(SiteConfig)
class SiteConfigAdmin(admin.ModelAdmin):
    list_display = ('titulo_site', 'nome', 'email', 'mostrar_popup_teste')
    fieldsets = (
        ('Identidade & Hero (PT-BR)', {
            'fields': ('titulo_site', 'nome', 'subtitulo_hero', 'github_url', 'linkedin_url', 'email'),
        }),
        ('Seções da Home (PT-BR)', {
            'fields': ('projetos_intro', 'sobre_resumo', 'contato_texto'),
        }),
        ('Rodapé (PT-BR)', {
            'fields': ('footer_texto', 'footer_subtexto'),
        }),
        ('Tradução em Inglês (EN-US)', {
            'fields': (
                'titulo_site_en',
                'subtitulo_hero_en',
                'projetos_intro_en',
                'sobre_resumo_en',
                'contato_texto_en',
                'footer_texto_en',
                'footer_subtexto_en',
                'popup_titulo_en',
                'popup_mensagem_en',
            ),
            'classes': ('collapse',),
        }),
        ('Popup de Ambiente de Testes', {
            'fields': ('mostrar_popup_teste', 'popup_titulo', 'popup_mensagem', 'popup_url', 'popup_url_label'),
            'classes': ('collapse',),
        }),
    )

    def has_add_permission(self, request) -> bool:
        return not SiteConfig.objects.exists()

    def has_delete_permission(self, request, obj=None) -> bool:
        return False


class TeamMemberExperienceInline(admin.StackedInline):
    model = TeamMemberExperience
    extra = 1
    fields = (
        ('ordem', 'empresa'),
        ('cargo', 'cargo_en'),
        ('periodo', 'periodo_en'),
        'descricao',
        'descricao_en',
    )


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('miniatura', 'nome', 'cargo', 'localizacao', 'ordem', 'mostrar_em_sobremim', 'ativo')
    list_display_links = ('miniatura', 'nome')
    list_editable = ('ordem', 'mostrar_em_sobremim', 'ativo')
    list_filter = ('ativo', 'mostrar_em_sobremim')
    search_fields = ('nome', 'cargo', 'cargo_en', 'competencias', 'localizacao')
    inlines = [TeamMemberExperienceInline]
    fieldsets = (
        ('Identificação (PT-BR)', {
            'fields': ('nome', 'cargo', 'localizacao', 'foto'),
        }),
        ('Links Sociais', {
            'fields': ('github_url', 'linkedin_url', 'portfolio_url'),
        }),
        ('Sobre e Competências (PT-BR)', {
            'fields': ('descricao_curta', 'bio', 'competencias'),
        }),
        ('Tradução em Inglês (EN-US)', {
            'fields': ('cargo_en', 'descricao_curta_en', 'bio_en', 'competencias_en'),
            'classes': ('collapse',),
        }),
        ('Exibição', {
            'fields': ('ordem', 'mostrar_em_sobremim', 'ativo'),
        }),
    )

    @admin.display(description='Foto')
    def miniatura(self, obj: TeamMember) -> str:
        if obj.foto:
            return format_html(
                '<img src="{}" style="height:40px;width:40px;object-fit:cover;border-radius:50%;" />',
                obj.foto.url,
            )
        return '—'


class ProjectSectionInline(admin.StackedInline):
    model = ProjectSection
    extra = 1
    fields = (
        ('ordem', 'titulo', 'titulo_en'),
        'itens',
        'itens_en',
    )


class ProjectGalleryImageInline(admin.StackedInline):
    model = ProjectGalleryImage
    extra = 1
    fields = (
        ('ordem', 'preview', 'imagem'),
        ('titulo', 'titulo_en'),
        ('descricao', 'descricao_en'),
        ('alt', 'alt_en'),
    )
    readonly_fields = ('preview',)

    @admin.display(description='Prévia')
    def preview(self, obj: ProjectGalleryImage) -> str:
        if obj.imagem:
            return format_html(
                '<img src="{}" style="height:48px;width:72px;object-fit:cover;border-radius:6px;" />',
                obj.imagem.url,
            )
        return '—'


class ProjectTechResourceInline(admin.TabularInline):
    model = ProjectTechResource
    extra = 1
    fields = ('ordem', 'rotulo', 'rotulo_en', 'valor', 'valor_en')


class ProjectExtraTabInline(admin.StackedInline):
    model = ProjectExtraTab
    extra = 0
    fields = (
        ('ordem', 'slug_aba'),
        ('titulo_aba', 'titulo_aba_en'),
        ('titulo_conteudo', 'titulo_conteudo_en'),
        'itens',
        'itens_en',
        ('badges', 'badges_en'),
    )


class ProjectVersionInline(admin.StackedInline):
    model = ProjectVersion
    extra = 0
    fields = (
        ('ordem', 'is_atual', 'tag', 'data'),
        ('titulo', 'titulo_en'),
        'descricao',
        'descricao_en',
        'badges',
        ('pasta_local', 'preview_url', 'preview_label'),
        ('link_texto', 'link_texto_en'),
    )


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('miniatura', 'nome', 'url_direta', 'ordem', 'publicado', 'destaque_home', 'atualizado_em')
    list_display_links = ('miniatura', 'nome')
    list_editable = ('ordem', 'publicado', 'destaque_home')
    list_filter = ('publicado', 'destaque_home', 'mostrar_aba_github')
    search_fields = ('nome', 'nome_en', 'slug', 'descricao_card', 'tags_card')
    prepopulated_fields = {'slug': ('nome',)}
    filter_horizontal = ('colaboradores',)
    inlines = [
        ProjectSectionInline,
        ProjectGalleryImageInline,
        ProjectTechResourceInline,
        ProjectExtraTabInline,
        ProjectVersionInline,
    ]
    fieldsets = (
        ('Identificação e URL Direta', {
            'fields': ('nome', 'slug', 'subtitulo', 'ordem', 'publicado', 'destaque_home'),
        }),
        ('Card da Home e Imagem', {
            'fields': ('imagem', 'imagem_alt', 'descricao_card', 'tags_card'),
        }),
        ('Descrição da Página do Projeto', {
            'fields': ('descricao_intro', 'badges_descricao'),
        }),
        ('Mensagem de Destaque (Opcional)', {
            'fields': (
                'mostrar_destaque',
                'destaque_titulo',
                'destaque_texto',
                'destaque_icone',
            ),
        }),
        ('Link do Projeto (Opcional)', {
            'fields': (
                'mostrar_link_externo',
                'link_externo',
                'link_externo_texto',
                'link_externo_icone',
            ),
        }),
        ('Colaboradores', {
            'fields': ('colaboradores',),
        }),
        ('Documentação: GitHub, Galeria e Recursos Técnicos', {
            'fields': (
                'mostrar_aba_github',
                'github_usuario',
                'github_repositorio',
                'galeria_intro',
                'recursos_titulo',
                'badges_recursos',
                'nota_tecnica',
            ),
        }),
        ('Tradução em Inglês (EN-US)', {
            'fields': (
                'nome_en',
                'subtitulo_en',
                'descricao_card_en',
                'tags_card_en',
                'descricao_intro_en',
                'badges_descricao_en',
                'destaque_titulo_en',
                'destaque_texto_en',
                'link_externo_texto_en',
                'galeria_intro_en',
                'recursos_titulo_en',
                'badges_recursos_en',
                'nota_tecnica_en',
            ),
            'classes': ('collapse',),
        }),
    )

    @admin.display(description='Capa')
    def miniatura(self, obj: Project) -> str:
        if obj.imagem:
            return format_html(
                '<img src="{}" style="height:40px;width:64px;object-fit:cover;border-radius:6px;" />',
                obj.imagem.url,
            )
        return '—'

    @admin.display(description='URL no site', ordering='slug')
    def url_direta(self, obj: Project) -> str:
        url = obj.get_absolute_url()
        return format_html('<a href="{}" target="_blank" rel="noopener noreferrer">{}</a>', url, url)


@admin.register(CustomPage)
class CustomPageAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'url_direta', 'mostrar_no_menu', 'ordem_menu', 'publicada', 'atualizado_em')
    list_editable = ('mostrar_no_menu', 'ordem_menu', 'publicada')
    list_filter = ('publicada', 'mostrar_no_menu')
    search_fields = ('titulo', 'titulo_en', 'slug', 'subtitulo', 'conteudo')
    prepopulated_fields = {'slug': ('titulo',)}
    fieldsets = (
        ('Identificação e URL Direta', {
            'fields': ('titulo', 'slug', 'subtitulo', 'publicada'),
        }),
        ('Menu da Home', {
            'fields': ('mostrar_no_menu', 'ordem_menu'),
        }),
        ('Conteúdo (PT-BR)', {
            'fields': ('imagem', 'conteudo'),
        }),
        ('Tradução em Inglês (EN-US)', {
            'fields': ('titulo_en', 'subtitulo_en', 'conteudo_en'),
            'classes': ('collapse',),
        }),
    )

    @admin.display(description='URL no site', ordering='slug')
    def url_direta(self, obj: CustomPage) -> str:
        url = obj.get_absolute_url()
        return format_html('<a href="{}" target="_blank" rel="noopener noreferrer">{}</a>', url, url)


class AboutHeaderTagInline(admin.TabularInline):
    model = AboutHeaderTag
    extra = 1
    fields = ('ordem', 'icone', 'texto', 'texto_en')


class AboutInfoItemInline(admin.TabularInline):
    model = AboutInfoItem
    extra = 1
    fields = ('ordem', 'icone', 'rotulo', 'rotulo_en', 'valor', 'valor_en')


@admin.register(AboutProfile)
class AboutProfileAdmin(admin.ModelAdmin):
    list_display = ('miniatura', 'titulo', 'subtitulo')
    list_display_links = ('miniatura', 'titulo')
    readonly_fields = ('miniatura',)
    inlines = [AboutHeaderTagInline, AboutInfoItemInline]
    fieldsets = (
        ('Cabeçalho & Foto (PT-BR)', {
            'fields': ('titulo', 'subtitulo', 'miniatura', 'foto'),
        }),
        ('Texto "Quem sou eu" (PT-BR)', {
            'fields': ('bio',),
        }),
        ('Tradução em Inglês (EN-US)', {
            'fields': ('titulo_en', 'subtitulo_en', 'bio_en'),
            'classes': ('collapse',),
        }),
    )

    @admin.display(description='Foto atual')
    def miniatura(self, obj: AboutProfile) -> str:
        if obj.foto:
            return format_html(
                '<img src="{}" style="height:44px;width:44px;object-fit:cover;border-radius:50%;" />',
                obj.foto.url,
            )
        return '—'

    def has_add_permission(self, request) -> bool:
        return not AboutProfile.objects.exists()

    def has_delete_permission(self, request, obj=None) -> bool:
        return False


class SkillInline(admin.TabularInline):
    model = Skill
    extra = 1
    fields = ('ordem', 'nome', 'nome_en', 'nivel')


@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = ('nome', 'icone', 'ordem', 'ativo')
    list_editable = ('ordem', 'ativo')
    list_filter = ('ativo',)
    search_fields = ('nome', 'nome_en')
    inlines = [SkillInline]
    fieldsets = (
        ('Categoria (PT-BR)', {
            'fields': ('nome', 'icone', 'ordem', 'ativo'),
        }),
        ('Tradução em Inglês (EN-US)', {
            'fields': ('nome_en',),
            'classes': ('collapse',),
        }),
    )


@admin.register(AboutExperience)
class AboutExperienceAdmin(admin.ModelAdmin):
    list_display = ('cargo', 'empresa', 'periodo', 'ordem', 'ativo')
    list_editable = ('ordem', 'ativo')
    list_filter = ('ativo', 'empresa')
    search_fields = ('cargo', 'cargo_en', 'empresa', 'descricao', 'tags')
    fieldsets = (
        ('Experiência (PT-BR)', {
            'fields': ('cargo', 'empresa', 'periodo', 'descricao', 'tags', 'ordem', 'ativo'),
        }),
        ('Tradução em Inglês (EN-US)', {
            'fields': ('cargo_en', 'periodo_en', 'descricao_en', 'tags_en'),
            'classes': ('collapse',),
        }),
    )


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('miniatura', 'titulo', 'tipo', 'instituicao', 'ano', 'ordem', 'ativo')
    list_display_links = ('miniatura', 'titulo')
    list_editable = ('ordem', 'ativo')
    list_filter = ('ativo', 'tipo', 'instituicao')
    search_fields = ('titulo', 'titulo_en', 'instituicao', 'ano')
    readonly_fields = ('miniatura',)
    fieldsets = (
        ('Certificado / Formação (PT-BR)', {
            'fields': ('titulo', 'tipo', 'instituicao', 'ano', 'icone', 'instituicao_icone', 'miniatura', 'imagem', 'legenda', 'ordem', 'ativo'),
        }),
        ('Tradução em Inglês (EN-US)', {
            'fields': ('titulo_en', 'tipo_en', 'legenda_en'),
            'classes': ('collapse',),
        }),
    )

    @admin.display(description='Prévia')
    def miniatura(self, obj: Certificate) -> str:
        if obj.imagem:
            return format_html(
                '<img src="{}" style="height:40px;width:64px;object-fit:cover;border-radius:6px;" />',
                obj.imagem.url,
            )
        return '—'
