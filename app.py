"""Aplicação Flask EcoFrankfurt para monitoramento de resíduos recicláveis."""

from __future__ import annotations

import io
import os
from datetime import datetime

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas

import database


TIPOS_VALIDOS = {"papel", "plástico", "vidro", "metal"}
USUARIO_PADRAO = "admin"
SENHA_PADRAO = "frankfurt2026"


app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "ecofrankfurt-dev-secret")
app.config["DATABASE_PATH"] = os.getenv(
    "DATABASE_PATH", os.path.join(os.path.dirname(__file__), "ecofrankfurt.db")
)


def get_db_path() -> str:
    """Retorna o caminho atual do banco de dados da aplicação."""
    return app.config["DATABASE_PATH"]


def is_logged_in() -> bool:
    """Verifica se o usuário está autenticado na sessão."""
    return bool(session.get("logged_in"))


def validate_coleta_form(data: str, tipo_material: str, peso_kg_raw: str) -> tuple[bool, str]:
    """Valida dados do formulário de coleta no backend."""
    if not data:
        return False, "A data da coleta é obrigatória."

    try:
        # Garante formato ISO YYYY-MM-DD
        datetime.strptime(data, "%Y-%m-%d")
    except ValueError:
        return False, "Data inválida. Use o formato YYYY-MM-DD."

    if tipo_material not in TIPOS_VALIDOS:
        return False, "Tipo de material inválido."

    try:
        peso = float(peso_kg_raw)
    except (TypeError, ValueError):
        return False, "Peso inválido. Informe um número."

    if peso <= 0:
        return False, "O peso deve ser maior que zero."

    if peso > 10000:
        return False, "Peso acima do limite permitido (10000 kg)."

    return True, ""


@app.before_request
def ensure_database() -> None:
    """Garante que o banco exista antes de cada requisição."""
    database.init_db(get_db_path())


@app.route("/", methods=["GET", "POST"])
def login():
    """Tela de login da aplicação."""
    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        senha = request.form.get("senha", "")

        if usuario == USUARIO_PADRAO and senha == SENHA_PADRAO:
            session["logged_in"] = True
            session["usuario"] = usuario
            flash("Login realizado com sucesso!", "success")
            return redirect(url_for("dashboard"))

        flash("Usuário ou senha inválidos.", "error")

    return render_template("login.html", page_title="Login")


@app.route("/logout")
def logout():
    """Encerra sessão e redireciona para login."""
    session.clear()
    flash("Você saiu da sessão.", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
def dashboard():
    """Exibe painel com indicadores e gráficos."""
    if not is_logged_in():
        flash("Faça login para acessar o dashboard.", "error")
        return redirect(url_for("login"))

    db_path = get_db_path()
    totais_material = database.get_totais_por_material(db_path)
    evolucao_mensal = database.get_evolucao_mensal(db_path)

    chart_data = {
        "materiais": {
            "labels": [item["tipo_material"].capitalize() for item in totais_material],
            "values": [item["total"] for item in totais_material],
        },
        "mensal": {
            "labels": [item["mes"] for item in evolucao_mensal],
            "values": [item["total"] for item in evolucao_mensal],
        },
    }

    context = {
        "page_title": "Dashboard",
        "total_geral": round(database.get_total_geral(db_path), 2),
        "total_mes": round(database.get_total_mes_atual(db_path), 2),
        "material_top": database.get_material_mais_coletado(db_path),
        "chart_data": chart_data,
    }
    return render_template("dashboard.html", **context)


@app.route("/registro", methods=["GET", "POST"])
def registro():
    """Cadastro de nova coleta."""
    if not is_logged_in():
        flash("Faça login para registrar coletas.", "error")
        return redirect(url_for("login"))

    if request.method == "POST":
        data = request.form.get("data", "").strip()
        tipo_material = request.form.get("tipo_material", "").strip().lower()
        peso_kg_raw = request.form.get("peso_kg", "").strip().replace(",", ".")
        observacao = request.form.get("observacao", "").strip()

        valido, mensagem = validate_coleta_form(data, tipo_material, peso_kg_raw)
        if not valido:
            flash(mensagem, "error")
            return render_template(
                "registro.html",
                page_title="Nova Coleta",
                form_data={
                    "data": data,
                    "tipo_material": tipo_material,
                    "peso_kg": request.form.get("peso_kg", ""),
                    "observacao": observacao,
                },
            )

        database.create_coleta(
            get_db_path(),
            data=data,
            tipo_material=tipo_material,
            peso_kg=float(peso_kg_raw),
            observacao=observacao or None,
        )
        flash("Coleta registrada com sucesso!", "success")
        return redirect(url_for("listagem"))

    return render_template("registro.html", page_title="Nova Coleta", form_data={})


@app.route("/listagem")
def listagem():
    """Lista todas as coletas registradas."""
    if not is_logged_in():
        flash("Faça login para visualizar as coletas.", "error")
        return redirect(url_for("login"))

    coletas = database.list_coletas(get_db_path())
    return render_template("listagem.html", page_title="Listagem de Coletas", coletas=coletas)


@app.route("/excluir/<int:coleta_id>", methods=["POST"])
def excluir(coleta_id: int):
    """Exclui uma coleta da base de dados."""
    if not is_logged_in():
        flash("Faça login para excluir coletas.", "error")
        return redirect(url_for("login"))

    removido = database.delete_coleta(get_db_path(), coleta_id)
    if removido:
        flash("Coleta excluída com sucesso.", "success")
    else:
        flash("Coleta não encontrada.", "error")
    return redirect(url_for("listagem"))


@app.route("/exportar-pdf")
def exportar_pdf():
    """Gera relatório PDF com dados resumidos e listagem de coletas."""
    if not is_logged_in():
        flash("Faça login para exportar relatórios.", "error")
        return redirect(url_for("login"))

    coletas = database.list_coletas(get_db_path())
    totais_material = database.get_totais_por_material(get_db_path())

    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    largura, altura = A4

    y = altura - 2 * cm
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(2 * cm, y, "Relatório EcoFrankfurt")

    y -= 0.8 * cm
    pdf.setFont("Helvetica", 10)
    pdf.drawString(2 * cm, y, f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}")

    y -= 1 * cm
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(2 * cm, y, "Resumo")

    y -= 0.6 * cm
    pdf.setFont("Helvetica", 10)
    pdf.drawString(2 * cm, y, f"Total geral coletado: {database.get_total_geral(get_db_path()):.2f} kg")

    y -= 0.5 * cm
    pdf.drawString(2 * cm, y, f"Total do mês atual: {database.get_total_mes_atual(get_db_path()):.2f} kg")

    y -= 0.5 * cm
    pdf.drawString(2 * cm, y, f"Material mais coletado: {database.get_material_mais_coletado(get_db_path())}")

    y -= 0.9 * cm
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(2 * cm, y, "Totais por material")

    pdf.setFont("Helvetica", 10)
    for item in totais_material:
        y -= 0.5 * cm
        if y < 2 * cm:
            pdf.showPage()
            y = altura - 2 * cm
            pdf.setFont("Helvetica", 10)
        pdf.drawString(2.2 * cm, y, f"- {item['tipo_material'].capitalize()}: {item['total']:.2f} kg")

    y -= 0.9 * cm
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(2 * cm, y, "Detalhamento das coletas")

    pdf.setFont("Helvetica", 9)
    for coleta in coletas:
        y -= 0.5 * cm
        if y < 2 * cm:
            pdf.showPage()
            y = altura - 2 * cm
            pdf.setFont("Helvetica", 9)
        linha = (
            f"#{coleta['id']} | {coleta['data']} | {coleta['tipo_material'].capitalize()} | "
            f"{coleta['peso_kg']:.2f} kg | Obs: {coleta['observacao'] or '-'}"
        )
        pdf.drawString(2 * cm, y, linha[:115])

    pdf.save()
    buffer.seek(0)

    nome_arquivo = f"relatorio_ecofrankfurt_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    return send_file(buffer, as_attachment=True, download_name=nome_arquivo, mimetype="application/pdf")


if __name__ == "__main__":
    app.run(debug=True)
