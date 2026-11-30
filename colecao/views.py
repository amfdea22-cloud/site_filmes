from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Genero, Filme
from .forms import FilmeForm


def filmes(request):
    termo_busca = request.GET.get("q", "").strip()
    status_filme = request.GET.get("status", "todos")
    if status_filme not in {"todos", "assistidos", "nao_assistidos"}:
        status_filme = "todos"

    generos = Genero.objects.all().order_by("nome")
    genero_selecionado_id = None
    valor_genero = request.GET.get("genero", "")
    if valor_genero.isdigit():
        genero_id = int(valor_genero)
        if generos.filter(pk=genero_id).exists():
            genero_selecionado_id = genero_id

    lista_filmes = Filme.objects.all().order_by("id")
    if termo_busca:
        lista_filmes = lista_filmes.filter(
            Q(titulo__icontains=termo_busca) | Q(diretor__icontains=termo_busca)
        )
    if status_filme == "assistidos":
        lista_filmes = lista_filmes.filter(assistido=True)
    elif status_filme == "nao_assistidos":
        lista_filmes = lista_filmes.filter(assistido=False)
    if genero_selecionado_id is not None:
        lista_filmes = lista_filmes.filter(genero_id=genero_selecionado_id)

    paginator = Paginator(lista_filmes, 10)
    page_obj = paginator.get_page(request.GET.get("page"))
    parametros_busca = request.GET.copy()
    parametros_busca.pop("page", None)
    if genero_selecionado_id is None:
        parametros_busca.pop("genero", None)

    dados = {
        "filmes": page_obj.object_list,
        "page_obj": page_obj,
        "total_filmes": paginator.count,
        "query_string": parametros_busca.urlencode(),
        "termo_busca": termo_busca,
        "status_filme": status_filme,
        "generos": generos,
        "genero_selecionado_id": genero_selecionado_id,
    }
    return render(request, "filmes.html", dados)


def novo_filme(request):
    if request.method == "POST":
        form = FilmeForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("/filmes/")
    else:
        form = FilmeForm()
    return render(request, "form_filme.html", {"form": form, "titulo": "Novo filme"})


def detalhe_filme(request, id):
    item = get_object_or_404(Filme, id=id)
    return render(request, "detalhe_filme.html", {"item": item})


def editar_filme(request, id):
    item = get_object_or_404(Filme, id=id)
    if request.method == "POST":
        form = FilmeForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            return redirect("/filmes/")
    else:
        form = FilmeForm(instance=item)
    return render(request, "form_filme.html", {"form": form, "titulo": "Editar filme"})


def excluir_filme(request, id):
    item = get_object_or_404(Filme, id=id)
    if request.method == "POST":
        item.delete()
        return redirect("/filmes/")
    return render(request, "excluir_filme.html", {"item": item})