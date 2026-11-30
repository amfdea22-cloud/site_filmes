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
