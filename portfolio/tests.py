import tempfile
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings

from .models import (
    AboutExperience,
    AboutHeaderTag,
    AboutInfoItem,
    AboutProfile,
    Certificate,
    CustomPage,
    Project,
    ProjectGalleryImage,
    ProjectSection,
    ProjectTechResource,
    SiteConfig,
    Skill,
    SkillCategory,
    TeamMember,
    TeamMemberExperience,
)


class PortfolioViewsAndModelsTests(TestCase):
    def setUp(self):
        SiteConfig.get_solo()
        self.project = Project.objects.create(
            nome='Proxmox VE',
            slug='proxmox',
            subtitulo='Virtualização • Clustering • LXC',
            descricao_card='Plataforma completa de virtualização.',
            tags_card='Virtualização, KVM, LXC',
            github_usuario='proxmox',
            github_repositorio='pve-manager',
            mostrar_aba_github=True,
            ordem=1,
            publicado=True,
            destaque_home=True,
        )

    def test_home_renders_particles_and_search(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="particles-canvas"')
        self.assertContains(response, 'id="searchInput"')
        self.assertContains(response, 'id="projectsGrid"')

    def test_projects_json_returns_root_urls(self):
        response = self.client.get('/projects.json')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['nome'], 'Proxmox VE')
        self.assertEqual(data[0]['url'], '/proxmox/')
        self.assertEqual(data[0]['tags'], ['Virtualização', 'KVM', 'LXC'])

    def test_project_root_url_and_append_slash(self):
        resp_slash = self.client.get('/proxmox/')
        self.assertEqual(resp_slash.status_code, 200)
        self.assertContains(resp_slash, 'Proxmox VE')
        self.assertContains(resp_slash, 'id="particles-canvas"')

        resp_no_slash = self.client.get('/proxmox')
        self.assertEqual(resp_no_slash.status_code, 301)
        self.assertTrue(resp_no_slash['Location'].endswith('/proxmox/'))

    def test_dynamic_project_is_immediately_served(self):
        Project.objects.create(
            nome='Grafana Stack',
            slug='grafana-stack',
            descricao_card='Monitoramento em tempo real.',
            tags_card='Grafana, Prometheus',
            ordem=2,
            publicado=True,
            destaque_home=True,
        )
        detail = self.client.get('/grafana-stack/')
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, 'Grafana Stack')

        urls = [item['url'] for item in self.client.get('/projects.json').json()]
        self.assertIn('/grafana-stack/', urls)

    def test_dynamic_custom_page_and_home_menu(self):
        CustomPage.objects.create(
            titulo='Homelab',
            slug='homelab',
            subtitulo='Infraestrutura pessoal',
            conteudo='Primeiro parágrafo.\n\nSegundo parágrafo.',
            mostrar_no_menu=True,
            ordem_menu=1,
            publicada=True,
        )
        home_resp = self.client.get('/')
        self.assertEqual(home_resp.status_code, 200)
        self.assertContains(home_resp, 'href="/homelab/"')
        self.assertContains(home_resp, '>Homelab</a>')

        page_resp = self.client.get('/homelab/')
        self.assertEqual(page_resp.status_code, 200)
        self.assertContains(page_resp, 'Homelab')
        self.assertContains(page_resp, 'Primeiro parágrafo.')
        self.assertContains(page_resp, 'Segundo parágrafo.')

    def test_reserved_and_duplicate_slug_validation(self):
        for bad_slug in ('admin', 'gerencia', 'idioma', 'versoes'):
            reserved = Project(nome='Reservado', slug=bad_slug, descricao_card='Teste')
            with self.assertRaises(ValidationError):
                reserved.full_clean()

        dup_page = CustomPage(titulo='Proxmox Page', slug='proxmox', conteudo='Texto')
        with self.assertRaises(ValidationError):
            dup_page.full_clean()

        CustomPage.objects.create(titulo='Contato Extra', slug='contato-extra', conteudo='Texto')
        dup_project = Project(nome='Contato Extra', slug='contato-extra', descricao_card='Desc')
        with self.assertRaises(ValidationError):
            dup_project.full_clean()

    def test_special_routes_and_gerencia_login(self):
        self.assertEqual(self.client.get('/sobremim/').status_code, 200)
        self.assertEqual(self.client.get('/sistemasolar/').status_code, 200)
        gerencia_login = self.client.get('/gerencia/login/')
        self.assertEqual(gerencia_login.status_code, 200)
        self.assertContains(gerencia_login, 'custom_admin.css')
        self.assertEqual(self.client.get('/admin/login/').status_code, 404)
        self.assertEqual(self.client.get('/nao-existe-xyz/').status_code, 404)

    def test_imported_portfolio_and_winserver_tabs(self):
        call_command('import_portfolio')
        self.assertEqual(Project.objects.count(), 23)

        portfolio_resp = self.client.get('/portfolio/')
        self.assertEqual(portfolio_resp.status_code, 200)
        self.assertContains(portfolio_resp, 'data-tab="versoes"')
        self.assertContains(portfolio_resp, 'data-src="/versoes/v2/"')
        self.assertContains(portfolio_resp, 'href="/versoes/v2/"')
        self.assertContains(portfolio_resp, 'data-src="/versoes/v1/"')
        self.assertContains(portfolio_resp, 'href="/versoes/v1/"')
        self.assertNotContains(portfolio_resp, 'old.tsnunes.com.br')

        win_resp = self.client.get('/winserver2025/')
        self.assertEqual(win_resp.status_code, 200)
        self.assertContains(win_resp, 'data-tab="config"')
        self.assertNotContains(win_resp, 'data-tab="github"')

        mc_resp = self.client.get('/mcarchive/')
        self.assertEqual(mc_resp.status_code, 200)
        self.assertContains(mc_resp, 'https://mcarchive.tsnunes.com.br')

        leilao_resp = self.client.get('/leilao-api/')
        self.assertEqual(leilao_resp.status_code, 200)
        self.assertContains(leilao_resp, 'https://azservs.com/')
        self.assertContains(leilao_resp, 'class="tab-btn active" data-tab="colaboradores"')
        self.assertContains(leilao_resp, 'Felipe Gomes da Silva')

        app_resp = self.client.get('/app-sharkord/')
        self.assertEqual(app_resp.status_code, 200)
        self.assertContains(app_resp, 'App Sharkord')

        sharkord_resp = self.client.get('/sharkord/')
        self.assertEqual(sharkord_resp.status_code, 200)
        self.assertContains(sharkord_resp, 'Contribuição Open Source')

        pelicano_resp = self.client.get('/pelicano/')
        self.assertEqual(pelicano_resp.status_code, 200)
        self.assertEqual(Project.objects.get(slug='pelicano').github_usuario, 'pelican-dev')
        self.assertContains(pelicano_resp, 'pelican\\u002Ddev')
        self.assertContains(pelicano_resp, 'panel')

    def test_versoes_slug_is_reserved(self):
        reserved = Project(nome='Versões', slug='versoes', descricao_card='Teste')
        with self.assertRaises(ValidationError):
            reserved.full_clean()

    def test_legacy_version_serve_rewrites_paths_and_blocks_traversal(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            v2 = root / 'v2'
            (v2 / 'assets' / 'css').mkdir(parents=True)
            (v2 / 'pages').mkdir(parents=True)

            (v2 / 'index.html').write_text(
                '<html><head><link rel="stylesheet" href="/assets/css/app.css"></head>'
                '<body><a href="/sobremim">Sobre</a></body></html>',
                encoding='utf-8',
            )
            (v2 / 'projects.json').write_text(
                '[{"nome": "Proxmox", "url": "/proxmox", "imagem": "assets/images/p.jpg"}]',
                encoding='utf-8',
            )
            (v2 / 'pages' / 'proxmox.html').write_text(
                '<a href="/" class="home-btn">Home</a><img src="/assets/images/p.jpg">',
                encoding='utf-8',
            )
            (v2 / 'assets' / 'css' / 'app.css').write_text('body{color:#fff}', encoding='utf-8')

            with override_settings(LEGACY_VERSIONS_ROOT=root):
                idx_resp = self.client.get('/versoes/v2/')
                self.assertEqual(idx_resp.status_code, 200)
                self.assertEqual(idx_resp.headers.get('X-Frame-Options'), 'SAMEORIGIN')
                self.assertContains(idx_resp, 'href="/versoes/v2/assets/css/app.css"')
                self.assertContains(idx_resp, 'href="/versoes/v2/sobremim"')

                json_resp = self.client.get('/versoes/v2/projects.json')
                self.assertEqual(json_resp.status_code, 200)
                self.assertEqual(json_resp.json()[0]['url'], '/versoes/v2/proxmox')

                page_resp = self.client.get('/versoes/v2/proxmox')
                self.assertEqual(page_resp.status_code, 200)
                self.assertContains(page_resp, 'href="/versoes/v2/"')
                self.assertContains(page_resp, 'src="/versoes/v2/assets/images/p.jpg"')

                css_resp = self.client.get('/versoes/v2/assets/css/app.css')
                self.assertEqual(css_resp.status_code, 200)
                css_resp.close()

                traversal_resp = self.client.get('/versoes/v2/../../manage.py')
                self.assertEqual(traversal_resp.status_code, 404)

                v1 = root / 'v1'
                (v1 / 'images').mkdir(parents=True)
                (v1 / 'index.html').write_text(
                    '<html><body><a href="/proxmox.html">Proxmox</a><img src="/images/logo.png"></body></html>',
                    encoding='utf-8',
                )
                (v1 / 'proxmox.html').write_text(
                    '<a href="/">Home</a><img src="/images/logo.png">',
                    encoding='utf-8',
                )
                (v1 / 'images' / 'logo.png').write_bytes(b'PNGDATA')

                v1_idx = self.client.get('/versoes/v1/')
                self.assertEqual(v1_idx.status_code, 200)
                self.assertContains(v1_idx, 'href="/versoes/v1/proxmox.html"')
                self.assertContains(v1_idx, 'src="/versoes/v1/images/logo.png"')

                v1_page = self.client.get('/versoes/v1/proxmox.html')
                self.assertEqual(v1_page.status_code, 200)
                self.assertContains(v1_page, 'href="/versoes/v1/"')
                self.assertContains(v1_page, 'src="/versoes/v1/images/logo.png"')

                v1_img = self.client.get('/versoes/v1/images/logo.png')
                self.assertEqual(v1_img.status_code, 200)
                v1_img.close()

    def test_sobremim_renders_only_sobremim_team_members(self):
        felipe = TeamMember.objects.create(
            nome='Felipe Gomes da Silva',
            cargo='Desenvolvedor Back End',
            localizacao='Itu, SP',
            portfolio_url='https://portfolio.felipegds.com/',
            competencias='Python, Django',
            mostrar_em_sobremim=True,
            ativo=True,
            ordem=1,
        )
        TeamMemberExperience.objects.create(
            member=felipe,
            cargo='Dev Full Stack',
            empresa='AutoEquip',
            periodo='2023-2025',
            descricao='Sistemas web.',
        )
        TeamMember.objects.create(
            nome='Lucas Carvalho',
            cargo='Server-Side Developer',
            mostrar_em_sobremim=False,
            ativo=True,
            ordem=2,
        )

        resp = self.client.get('/sobremim/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Felipe Gomes da Silva')
        self.assertContains(resp, 'https://portfolio.felipegds.com/')
        self.assertContains(resp, 'id="team-members-data"')
        self.assertNotContains(resp, 'Lucas Carvalho')

    def test_project_collaborators_tab_and_warmon_style_external_link(self):
        felipe = TeamMember.objects.create(
            nome='Felipe Gomes da Silva',
            cargo='Desenvolvedor Back End',
            mostrar_em_sobremim=True,
            ativo=True,
        )
        lucas = TeamMember.objects.create(
            nome='Lucas Carvalho',
            cargo='Server-Side Developer',
            mostrar_em_sobremim=False,
            ativo=True,
        )
        warmon = Project.objects.create(
            nome='Warmon',
            slug='warmon',
            descricao_card='Jogo FPS multiplayer.',
            mostrar_link_externo=True,
            link_externo='https://warmon.com.br',
            link_externo_texto='Warmon',
            link_externo_icone='fas fa-gamepad',
            mostrar_aba_github=False,
            publicado=True,
            destaque_home=True,
        )
        warmon.colaboradores.add(felipe, lucas)

        resp = self.client.get('/warmon/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'https://warmon.com.br')
        self.assertContains(resp, 'fas fa-gamepad')
        self.assertContains(resp, 'class="tab-btn active" data-tab="colaboradores"')
        self.assertContains(resp, 'class="tab-content active" id="tab-colaboradores"')
        self.assertEqual(resp.content.decode().count('id="tab-colaboradores"'), 1)
        self.assertContains(resp, 'Felipe Gomes da Silva')
        self.assertContains(resp, 'Lucas Carvalho')
        self.assertContains(resp, 'id="team-modal"')
        self.assertContains(resp, 'id="team-members-data"')

    def test_destaque_and_link_externo_respect_enable_flags(self):
        proj = Project.objects.create(
            nome='Projeto Opcional',
            slug='projeto-opcional',
            descricao_card='Descrição principal.',
            mostrar_destaque=False,
            destaque_titulo='Contribuição Open Source',
            destaque_texto='Texto de destaque oculto quando desabilitado.',
            destaque_icone='fas fa-language',
            mostrar_link_externo=False,
            link_externo='https://exemplo.tsnunes.com.br',
            link_externo_texto='Abrir Exemplo',
            link_externo_icone='fas fa-globe',
            publicado=True,
        )

        off_resp = self.client.get('/projeto-opcional/')
        self.assertEqual(off_resp.status_code, 200)
        self.assertNotContains(off_resp, 'project-callout')
        self.assertNotContains(off_resp, 'Texto de destaque oculto quando desabilitado.')
        self.assertNotContains(off_resp, 'project-external-link-wrap')
        self.assertNotContains(off_resp, 'https://exemplo.tsnunes.com.br')

        proj.mostrar_destaque = True
        proj.mostrar_link_externo = True
        proj.save()

        on_resp = self.client.get('/projeto-opcional/')
        self.assertEqual(on_resp.status_code, 200)
        self.assertContains(on_resp, 'project-callout')
        self.assertContains(on_resp, 'fas fa-language')
        self.assertContains(on_resp, 'Contribuição Open Source')
        self.assertContains(on_resp, 'Texto de destaque oculto quando desabilitado.')
        self.assertContains(on_resp, 'project-external-link-wrap')
        self.assertContains(on_resp, 'fas fa-globe')
        self.assertContains(on_resp, 'https://exemplo.tsnunes.com.br')
        self.assertContains(on_resp, 'Abrir Exemplo')

    def test_bilingual_switch_and_english_fields(self):
        bilingual = Project.objects.create(
            nome='Projeto PT',
            nome_en='Project EN',
            slug='projeto-en',
            subtitulo='Subtítulo PT',
            subtitulo_en='Subtitle EN',
            descricao_card='Resumo PT',
            descricao_card_en='Summary EN',
            tags_card='Infra, Rede',
            tags_card_en='Infra, Network',
            mostrar_destaque=True,
            destaque_titulo='Contribuição',
            destaque_titulo_en='Contribution',
            destaque_texto='Texto PT',
            destaque_texto_en='English callout text',
            mostrar_link_externo=True,
            link_externo='https://example.com',
            link_externo_texto='Acessar',
            link_externo_texto_en='Visit Project',
            nota_tecnica='Nota PT',
            nota_tecnica_en='English technical note',
            publicado=True,
            destaque_home=True,
        )
        ProjectSection.objects.create(
            project=bilingual,
            titulo='Arquitetura',
            titulo_en='Architecture',
            itens='Item um: Valor PT',
            itens_en='Item one: Value EN',
        )
        ProjectGalleryImage.objects.create(
            project=bilingual,
            imagem='projects/gallery/sample.jpg',
            titulo='Tela PT',
            titulo_en='Screen EN',
            descricao='Legenda PT',
            descricao_en='Caption EN',
        )
        ProjectTechResource.objects.create(
            project=bilingual,
            rotulo='Banco',
            rotulo_en='Database',
            valor='PostgreSQL PT',
            valor_en='PostgreSQL EN',
        )
        TeamMember.objects.create(
            nome='Felipe Gomes',
            cargo='Desenvolvedor Back End',
            cargo_en='Back-End Developer',
            mostrar_em_sobremim=True,
            ativo=True,
        )
        cat = SkillCategory.objects.create(nome='Virtualização', nome_en='Virtualization', ativo=True)
        Skill.objects.create(category=cat, nome='Proxmox VE', nivel=95)

        # Padrão PT-BR com seletor de bandeiras presente
        home_pt = self.client.get('/')
        self.assertContains(home_pt, 'Meus Projetos')
        self.assertContains(home_pt, '/idioma/pt/')
        self.assertContains(home_pt, '/idioma/en/')

        # Troca para EN via rota /idioma/en/
        switch_resp = self.client.get('/idioma/en/?next=/')
        self.assertEqual(switch_resp.status_code, 302)
        self.assertEqual(switch_resp.cookies['site_lang'].value, 'en')

        home_en = self.client.get('/')
        self.assertContains(home_en, 'My Projects')
        self.assertContains(home_en, 'About Me')

        json_en = self.client.get('/projects.json').json()
        item_en = next(x for x in json_en if x['url'] == '/projeto-en/')
        self.assertEqual(item_en['nome'], 'Project EN')
        self.assertEqual(item_en['descricao'], 'Summary EN')
        self.assertEqual(item_en['tags'], ['Infra', 'Network'])

        # Fallback automático para PT quando projeto não tem *_en preenchido
        proxmox_en = next(x for x in json_en if x['url'] == '/proxmox/')
        self.assertEqual(proxmox_en['nome'], 'Proxmox VE')

        detail_en = self.client.get('/projeto-en/')
        self.assertEqual(detail_en.status_code, 200)
        self.assertContains(detail_en, 'Project EN')
        self.assertContains(detail_en, 'Subtitle EN')
        self.assertContains(detail_en, 'English callout text')
        self.assertContains(detail_en, 'Visit Project')
        self.assertContains(detail_en, 'Architecture')
        self.assertContains(detail_en, 'Value EN')
        self.assertContains(detail_en, 'Screen EN')
        self.assertContains(detail_en, 'Caption EN')
        self.assertContains(detail_en, 'Database:')
        self.assertContains(detail_en, 'PostgreSQL EN')
        self.assertContains(detail_en, 'English technical note')
        self.assertContains(detail_en, '/idioma/en/')

        sobre_en = self.client.get('/sobremim/')
        self.assertEqual(sobre_en.status_code, 200)
        self.assertContains(sobre_en, 'Technical Skills')
        self.assertContains(sobre_en, 'Virtualization')
        self.assertContains(sobre_en, 'Back-End Developer')
        self.assertContains(sobre_en, '/idioma/pt/')

    def test_sobremim_100_percent_editable_and_gerencia_pages(self):
        profile = AboutProfile.get_solo()
        profile.titulo = 'Perfil Técnico'
        profile.titulo_en = 'Technical Profile'
        profile.subtitulo = 'Subtítulo Custom PT'
        profile.subtitulo_en = 'Custom Subtitle EN'
        profile.bio = 'Parágrafo editado PT.'
        profile.bio_en = 'Edited English paragraph.'
        profile.save()

        AboutHeaderTag.objects.create(profile=profile, texto='Cloud PT', texto_en='Cloud EN', icone='fas fa-cloud')
        AboutInfoItem.objects.create(
            profile=profile,
            rotulo='Localização',
            rotulo_en='Location',
            valor='Porto Alegre, RS',
            valor_en='Porto Alegre, Brazil',
            icone='fas fa-map-marker-alt',
        )
        cat = SkillCategory.objects.create(nome='Redes PT', nome_en='Networking EN', ativo=True)
        Skill.objects.create(category=cat, nome='pfSense PT', nome_en='pfSense EN', nivel=91)
        AboutExperience.objects.create(
            cargo='Engenheiro DevOps',
            cargo_en='DevOps Engineer',
            empresa='Cloud Corp',
            periodo='2025 – Atual',
            periodo_en='2025 – Present',
            descricao='Descrição da vaga PT.',
            descricao_en='Job description EN.',
            tags='Docker, Kubernetes',
            tags_en='Docker, K8s',
            ativo=True,
        )
        Certificate.objects.create(
            titulo='Certificado Linux PT',
            titulo_en='Linux Certificate EN',
            tipo='Certificado',
            tipo_en='Certificate',
            instituicao='LPI',
            ano='2026',
            ativo=True,
        )

        pt_resp = self.client.get('/sobremim/')
        self.assertEqual(pt_resp.status_code, 200)
        self.assertContains(pt_resp, 'Perfil Técnico')
        self.assertContains(pt_resp, 'Subtítulo Custom PT')
        self.assertContains(pt_resp, 'Parágrafo editado PT.')
        self.assertContains(pt_resp, 'Porto Alegre, RS')
        self.assertContains(pt_resp, 'Redes PT')
        self.assertContains(pt_resp, '91%')
        self.assertContains(pt_resp, 'Engenheiro DevOps')
        self.assertContains(pt_resp, 'Certificado Linux PT')

        self.client.get('/idioma/en/?next=/sobremim/')
        en_resp = self.client.get('/sobremim/')
        self.assertEqual(en_resp.status_code, 200)
        self.assertContains(en_resp, 'Technical Profile')
        self.assertContains(en_resp, 'Custom Subtitle EN')
        self.assertContains(en_resp, 'Edited English paragraph.')
        self.assertContains(en_resp, 'Porto Alegre, Brazil')
        self.assertContains(en_resp, 'Networking EN')
        self.assertContains(en_resp, 'DevOps Engineer')
        self.assertContains(en_resp, 'Job description EN.')
        self.assertContains(en_resp, 'Linux Certificate EN')

        User = get_user_model()
        superuser = User.objects.create_superuser(username='admin_test', email='a@b.com', password='secret')
        self.client.force_login(superuser)
        for admin_path in (
            '/gerencia/portfolio/aboutprofile/',
            '/gerencia/portfolio/skillcategory/',
            '/gerencia/portfolio/aboutexperience/',
            '/gerencia/portfolio/certificate/',
        ):
            self.assertEqual(self.client.get(admin_path).status_code, 200)

    def test_image_files_deleted_from_disk_on_delete_and_replace(self):
        with tempfile.TemporaryDirectory() as tmpmedia:
            with override_settings(MEDIA_ROOT=tmpmedia):
                media_root = Path(tmpmedia)
                first_upload = SimpleUploadedFile('foto1.jpg', b'fake-image-1', content_type='image/jpeg')
                gal = ProjectGalleryImage.objects.create(
                    project=self.project,
                    imagem=first_upload,
                    titulo='Foto 1',
                )
                first_path = media_root / gal.imagem.name
                self.assertTrue(first_path.is_file())

                # Substituir a imagem deve apagar a anterior do disco
                second_upload = SimpleUploadedFile('foto2.jpg', b'fake-image-2', content_type='image/jpeg')
                gal.imagem = second_upload
                gal.save()
                second_path = media_root / gal.imagem.name
                self.assertFalse(first_path.exists())
                self.assertTrue(second_path.is_file())

                # Se outro registro aponta para o mesmo arquivo, excluir um não deve apagar do disco
                shared_rel = gal.imagem.name
                gal_clone = ProjectGalleryImage.objects.create(
                    project=self.project,
                    imagem=shared_rel,
                    titulo='Clone',
                )
                gal.delete()
                self.assertTrue(second_path.is_file())

                # Excluir o último registro que referencia o arquivo apaga do disco
                gal_clone.delete()
                self.assertFalse(second_path.exists())

    def test_security_hardening_dotfiles_cookies_and_settings(self):
        from django.conf import settings

        self.assertTrue(settings.SESSION_COOKIE_HTTPONLY)
        self.assertTrue(settings.SECURE_CONTENT_TYPE_NOSNIFF)
        self.assertEqual(settings.FILE_UPLOAD_PERMISSIONS, 0o644)

        lang_resp = self.client.get('/idioma/en/?next=/')
        self.assertEqual(lang_resp.status_code, 302)
        lang_cookie = lang_resp.cookies['site_lang']
        self.assertEqual(lang_cookie.value, 'en')
        self.assertTrue(lang_cookie['httponly'])
        self.assertEqual(lang_cookie['samesite'], 'Lax')

        with tempfile.TemporaryDirectory() as tmpdir:
            v2 = Path(tmpdir) / 'v2'
            (v2 / '.git').mkdir(parents=True)
            (v2 / '.env').write_text('SECRET=123', encoding='utf-8')
            (v2 / '.git' / 'config').write_text('[core]', encoding='utf-8')
            (v2 / 'index.html').write_text('<h1>OK</h1>', encoding='utf-8')

            with override_settings(LEGACY_VERSIONS_ROOT=Path(tmpdir)):
                self.assertEqual(self.client.get('/versoes/v2/').status_code, 200)
                self.assertEqual(self.client.get('/versoes/v2/.env').status_code, 404)
                self.assertEqual(self.client.get('/versoes/v2/.git/config').status_code, 404)


