from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from .models import Filme, Genero


class FilmeFotoTests(TestCase):
    def test_novo_filme_pode_receber_foto(self):
        genero = Genero.objects.create(nome="Drama")
        foto = SimpleUploadedFile(
            "capa.gif",
            (
                b"GIF89a"
                b"\x01\x00\x01\x00\x80\x00\x00"
                b"\x00\x00\x00\xff\xff\xff"
                b"!\xf9\x04\x01\x00\x00\x00\x00,"
                b"\x00\x00\x00\x00\x01\x00\x01\x00\x00"
                b"\x02\x02D\x01\x00;"
            ),
            content_type="image/gif",
        )

        response = self.client.post(
            "/filmes/novo/",
            {
                "titulo": "Filme com foto",
                "diretor": "Diretor",
                "ano": 2026,
                "assistido": "on",
                "genero": genero.id,
                "foto": foto,
            },
        )

        self.assertRedirects(response, "/filmes/")
        filme = Filme.objects.get(titulo="Filme com foto")
        self.assertTrue(filme.foto)
        self.assertTrue(filme.foto.name.startswith("filmes/capa"))


class BuscaFilmesTests(TestCase):
    def setUp(self):
        self.drama = Genero.objects.create(nome="Drama")
        self.ficcao = Genero.objects.create(nome="Ficção Científica")
        Filme.objects.create(
            titulo="Noite de Verão",
            diretor="Ana Costa",
            ano=2024,
            assistido=True,
            genero=self.drama,
        )
        Filme.objects.create(
            titulo="Além do Azul",
            diretor="Bruno Lima",
            ano=2023,
            genero=self.ficcao,
        )

    def test_busca_por_titulo_sem_diferenciar_maiusculas(self):
        response = self.client.get("/filmes/", {"q": "NOITE"})

        self.assertContains(response, "Noite de Verão")
        self.assertNotContains(response, "Além do Azul")

    def test_busca_por_diretor(self):
        response = self.client.get("/filmes/", {"q": "Bruno"})

        self.assertContains(response, "Além do Azul")
        self.assertNotContains(response, "Noite de Verão")

    def test_busca_sem_resultado_preserva_termo_e_exibe_mensagem(self):
        response = self.client.get("/filmes/", {"q": "Inexistente"})

        self.assertContains(response, "Nenhum filme encontrado")
        self.assertContains(response, 'value="Inexistente"')

    def test_filtra_filmes_assistidos(self):
        response = self.client.get("/filmes/", {"status": "assistidos"})

        self.assertContains(response, "Noite de Verão")
        self.assertNotContains(response, "Além do Azul")

    def test_filtra_filmes_nao_assistidos(self):
        response = self.client.get("/filmes/", {"status": "nao_assistidos"})

        self.assertContains(response, "Além do Azul")
        self.assertNotContains(response, "Noite de Verão")

    def test_filtra_por_categoria(self):
        response = self.client.get("/filmes/", {"genero": self.ficcao.id})

        self.assertContains(response, "Além do Azul")
        self.assertNotContains(response, "Noite de Verão")
        self.assertContains(response, f'value="{self.ficcao.id}" selected')

    def test_combina_busca_e_filtro_de_status(self):
        response = self.client.get(
            "/filmes/", {"q": "NOITE", "status": "nao_assistidos"}
        )

        self.assertContains(response, "Nenhum filme encontrado")
        self.assertContains(response, 'value="NOITE"')

    def test_combina_busca_status_e_categoria(self):
        response = self.client.get(
            "/filmes/",
            {
                "q": "AZUL",
                "status": "nao_assistidos",
                "genero": self.ficcao.id,
            },
        )

        self.assertContains(response, "Além do Azul")
        self.assertNotContains(response, "Noite de Verão")
        self.assertContains(response, f'value="{self.ficcao.id}" selected')

    def test_paginacao_tem_dez_filmes_e_preserva_busca_e_filtro(self):
        for numero in range(1, 12):
            Filme.objects.create(
                titulo=f"Cinema {numero}",
                diretor="Diretor",
                ano=2024,
                genero=self.ficcao,
            )

        response = self.client.get(
            "/filmes/",
            {
                "q": "Cinema",
                "status": "nao_assistidos",
                "genero": self.ficcao.id,
            },
        )

        self.assertEqual(len(response.context["filmes"]), 10)
        self.assertContains(response, "Próxima")
        self.assertContains(response, "Última")
        self.assertContains(response, 'aria-disabled="true">« Primeira</span>')
        self.assertContains(
            response,
            f"q=Cinema&amp;status=nao_assistidos&amp;genero={self.ficcao.id}&amp;page=2",
        )

        segunda_pagina = self.client.get(
            "/filmes/",
            {
                "q": "Cinema",
                "status": "nao_assistidos",
                "genero": self.ficcao.id,
                "page": 2,
            },
        )

        self.assertEqual(len(segunda_pagina.context["filmes"]), 1)
        self.assertContains(segunda_pagina, "« Primeira")
        self.assertContains(
            segunda_pagina,
            f"q=Cinema&amp;status=nao_assistidos&amp;genero={self.ficcao.id}&amp;page=1",
        )
        self.assertContains(segunda_pagina, "Anterior")
        self.assertContains(
            segunda_pagina,
            'aria-disabled="true">Próxima →</span>',
        )
        self.assertContains(
            segunda_pagina,
            'aria-disabled="true">Última »</span>',
        )
