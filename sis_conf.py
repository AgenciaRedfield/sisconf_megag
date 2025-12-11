import flet as ft
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib import colors as pdf_colors
from reportlab.graphics.barcode import qr
from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import Drawing
import os
from datetime import datetime

# --- CONFIGURAÇÃO DE IDENTIDADE VISUAL MEGA G ---
COR_PRIMARIA = "#084f85"  # Azul Mega G
COR_SECUNDARIA = "#FFFFFF"
COR_FUNDO = "#F5F5F5"
COR_TEXTO = "#333333"
COR_SUCESSO = "#2E7D32" 
COR_ERRO = "#C62828"    

# --- DADOS DE TESTE (MOCK) ---
PEDIDOS_MOCK = {
    "1001": {
        "cliente": "MERCADINHO DO JOAO LTDA",
        "fantasia": "MERCADINHO DO JOAO",
        "cidade": "OSASCO - SP",
        "bairro": "VILA YARA",
        "rota": "ROTA 05 - ZONA OESTE",
        "vendedor": "CARLOS ALMEIDA",
        "peso_bruto": "15.4 kg",
        "total_volumes": 1,
        "itens": {
            "78910": {"nome": "CX OLEO DE SOJA LIZA", "qtd": 1},
            "78920": {"nome": "FARDO ARROZ CAMIL 5KG", "qtd": 2},
        }
    },
    # NOVO PEDIDO COM 3 VOLUMES
    "1002": {
        "cliente": "SUPERMERCADO BOA COMPRA",
        "fantasia": "BOA COMPRA",
        "cidade": "BARUERI - SP",
        "bairro": "ALPHAVILLE",
        "rota": "ROTA 08 - GRANDE SP",
        "vendedor": "FERNANDA SOUZA",
        "peso_bruto": "45.2 kg",
        "total_volumes": 3, # Simula 3 caixas
        "itens": {
            "78930": {"nome": "CX LEITE CONDENSADO", "qtd": 10},
            "78940": {"nome": "CX SABAO EM PO OMO", "qtd": 5},
            "78950": {"nome": "FD FEIJAO CARIOCA", "qtd": 4}
        }
    }
}

def main(page: ft.Page):
    page.title = "Expedição Mega G Alimentos"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window_bgcolor = COR_FUNDO
    page.bgcolor = COR_FUNDO
    
    estado_pedido = {"id": None, "dados": None, "conferido": {}}

    # --- FUNÇÕES DE LÓGICA ---
    
    def gerar_pdf(e):
        if not estado_pedido["dados"]: return
        
        dados = estado_pedido["dados"]
        id_ped = estado_pedido["id"]
        qtd_volumes = dados.get("total_volumes", 1)
        
        largura, altura = 150*mm, 100*mm
        nome_arq = f"etiqueta_megag_{id_ped}.pdf"
        c = canvas.Canvas(nome_arq, pagesize=(largura, altura))
        
        # LOOP PARA GERAR UMA ETIQUETA POR VOLUME
        for i in range(1, qtd_volumes + 1):
            
            # 1. Cabeçalho
            c.setFillColor(pdf_colors.HexColor(COR_PRIMARIA))
            c.rect(0, 85*mm, largura, 15*mm, fill=1, stroke=0)
            
            logo_path = "assets/logo_megag.png"
            if os.path.exists(logo_path):
                c.drawImage(logo_path, 5*mm, 86.5*mm, width=40*mm, height=12*mm, mask='auto')
            else:
                c.setFillColor(pdf_colors.white)
                c.setFont("Helvetica-Bold", 16)
                c.drawString(5*mm, 90*mm, "MEGA G ALIMENTOS")
            
            c.setFillColor(pdf_colors.white)
            data_hora = datetime.now().strftime("%d/%m/%Y %H:%M")
            c.setFont("Helvetica", 10)
            c.drawRightString(145*mm, 90*mm, f"Impresso em: {data_hora}")

            # 2. Informações
            c.setFillColor(pdf_colors.black)
            c.setFont("Helvetica-Bold", 10)
            c.drawString(5*mm, 78*mm, "DESTINATÁRIO:")
            c.setFont("Helvetica-Bold", 14)
            c.drawString(5*mm, 72*mm, dados["cliente"][:35]) 
            
            c.setFont("Helvetica", 11)
            c.drawString(5*mm, 65*mm, f"{dados['bairro']} - {dados['cidade']}")
            c.drawString(5*mm, 58*mm, f"Rota: {dados['rota']}")
            
            c.setStrokeColor(pdf_colors.gray)
            c.line(5*mm, 52*mm, 145*mm, 52*mm)

            c.setFont("Helvetica", 10)
            c.drawString(5*mm, 45*mm, f"Pedido: {id_ped}")
            c.drawString(50*mm, 45*mm, f"Vendedor: {dados['vendedor']}")
            
            # 3. Volume Dinâmico
            c.setStrokeColor(pdf_colors.black)
            c.setLineWidth(2)
            c.rect(100*mm, 10*mm, 45*mm, 35*mm)
            c.setFont("Helvetica-Bold", 12)
            c.drawCentredString(122.5*mm, 38*mm, "VOLUME")
            
            # Exibe ex: 1/3, 2/3, 3/3
            c.setFont("Helvetica-Bold", 40)
            c.drawCentredString(122.5*mm, 18*mm, f"{i}/{qtd_volumes}")

            c.setFont("Helvetica-Bold", 12)
            c.drawString(5*mm, 15*mm, f"PESO BRUTO: {dados['peso_bruto']}")

            # QR Code Inteligente (Formato: PEDIDO-VOLUME, ex: 1002-1)
            qr_data = f"{id_ped}-{i}"
            qr_code = qr.QrCodeWidget(qr_data)
            bounds = qr_code.getBounds()
            w, h = bounds[2] - bounds[0], bounds[3] - bounds[1]
            tamanho_qr = 25*mm
            d = Drawing(tamanho_qr, tamanho_qr, transform=[tamanho_qr/w, 0, 0, tamanho_qr/h, 0, 0])
            d.add(qr_code)
            renderPDF.draw(d, c, 120*mm, 50*mm) 
            
            c.setFont("Helvetica", 8)
            c.drawCentredString(132.5*mm, 46*mm, f"Vol {i}")

            # Finaliza a página atual e prepara a próxima (se houver)
            c.showPage()

        c.save()
        try:
            os.startfile(nome_arq)
            page.snack_bar = ft.SnackBar(ft.Text(f"Geradas {qtd_volumes} etiquetas para o pedido {id_ped}"), bgcolor=ft.Colors.GREEN)
        except:
            page.snack_bar = ft.SnackBar(ft.Text(f"PDF Salvo com {qtd_volumes} pgs"), bgcolor=ft.Colors.GREEN)
        page.snack_bar.open = True
        page.update()

    def verificar_conferencia():
        dados = estado_pedido["dados"]
        conf = estado_pedido["conferido"]
        completo = all(conf.get(ean, 0) == info["qtd"] for ean, info in dados["itens"].items())
        
        if completo:
            btn_imprimir.disabled = False
            btn_imprimir.text = f"FINALIZAR (Gerar {dados.get('total_volumes', 1)} Etiquetas)"
            btn_imprimir.bgcolor = ft.Colors.GREEN
            btn_imprimir.icon = ft.Icons.PRINT
            page.snack_bar = ft.SnackBar(ft.Text("CONFERÊNCIA FINALIZADA!"), bgcolor="green")
            page.snack_bar.open = True
        else:
            btn_imprimir.disabled = True
            btn_imprimir.text = f"Conferência em Andamento... ({calcular_progresso()}%)"
            btn_imprimir.bgcolor = ft.Colors.GREY
        page.update()

    def calcular_progresso():
        if not estado_pedido["dados"]: return 0
        total_itens = sum(i["qtd"] for i in estado_pedido["dados"]["itens"].values())
        total_bipado = sum(estado_pedido["conferido"].values())
        return int((total_bipado / total_itens) * 100)

    def processar_bipagem(e):
        ean = txt_bip.value.strip()
        txt_bip.value = ""
        txt_bip.focus()
        
        if not estado_pedido["dados"]: return
        dados = estado_pedido["dados"]
        
        if ean in dados["itens"]:
            qtd_max = dados["itens"][ean]["qtd"]
            qtd_atual = estado_pedido["conferido"].get(ean, 0)
            if qtd_atual < qtd_max:
                estado_pedido["conferido"][ean] = qtd_atual + 1
                atualizar_tabela()
                verificar_conferencia()
            else:
                mostrar_erro(f"Item {ean} já atingiu a quantidade!")
        else:
            mostrar_erro(f"PRODUTO {ean} NÃO CONSTA NO PEDIDO!")

    def mostrar_erro(msg):
        page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor="red")
        page.snack_bar.open = True
        page.update()

    def carregar_pedido(e):
        ped_id = txt_pedido.value
        if ped_id in PEDIDOS_MOCK:
            estado_pedido["id"] = ped_id
            estado_pedido["dados"] = PEDIDOS_MOCK[ped_id]
            estado_pedido["conferido"] = {k: 0 for k in PEDIDOS_MOCK[ped_id]["itens"]}
            lbl_cliente.value = estado_pedido['dados']['cliente']
            lbl_rota.value = f"{estado_pedido['dados']['rota']} | {estado_pedido['dados']['cidade']}"
            atualizar_tabela()
            page.go("/sistema")
        else:
            txt_pedido.error_text = "Pedido não encontrado"
            page.update()

    def atualizar_tabela():
        lista_itens.controls.clear()
        dados = estado_pedido["dados"]
        for ean, info in dados["itens"].items():
            qtd_ped = info["qtd"]
            qtd_conf = estado_pedido["conferido"].get(ean, 0)
            esta_completo = qtd_conf == qtd_ped
            cor_bg = ft.Colors.GREEN_50 if esta_completo else ft.Colors.WHITE
            cor_borda = ft.Colors.GREEN if esta_completo else ft.Colors.GREY_300
            icone = ft.Icons.CHECK_CIRCLE if esta_completo else ft.Icons.RADIO_BUTTON_UNCHECKED
            cor_icone = ft.Colors.GREEN if esta_completo else ft.Colors.GREY
            
            card = ft.Container(
                bgcolor=cor_bg, border=ft.border.all(1, cor_borda), border_radius=8, padding=10,
                content=ft.Row([
                    ft.Icon(icone, color=cor_icone, size=30),
                    ft.Column([
                        ft.Text(info["nome"], weight="bold", size=16, color=COR_TEXTO),
                        ft.Text(f"EAN: {ean}", size=12, color=ft.Colors.GREY_700),
                    ], expand=True),
                    ft.Container(padding=10, bgcolor=ft.Colors.WHITE, border_radius=8,
                        content=ft.Text(f"{qtd_conf} / {qtd_ped}", size=20, weight="bold", color=COR_PRIMARIA))
                ])
            )
            lista_itens.controls.append(card)
        page.update()

    # --- LÓGICA DE AUDITORIA (ATUALIZADA) ---
    def processar_leitura_audit(e):
        codigo_lido = txt_audit_qr.value.strip()
        txt_audit_qr.value = ""
        txt_audit_qr.focus()
        
        # Parse do QR Code (formato esperado: "ID" ou "ID-VOL")
        if "-" in codigo_lido:
            ped_id, vol_id = codigo_lido.split("-")
        else:
            ped_id, vol_id = codigo_lido, "1"

        card_resultado_audit.content = None
        
        if ped_id in PEDIDOS_MOCK:
            dados = PEDIDOS_MOCK[ped_id]
            total_vols = dados.get("total_volumes", 1)
            
            # Validação Visual
            card_resultado_audit.bgcolor = COR_SUCESSO
            card_resultado_audit.content = ft.Column([
                ft.Row([
                    ft.Icon(ft.Icons.CHECK_CIRCLE, color=ft.Colors.WHITE, size=60),
                    ft.Column([
                         ft.Text("VOLUME LIBERADO", color=ft.Colors.WHITE, size=24, weight="bold"),
                         ft.Text(f"Volume {vol_id} de {total_vols} validado", color=ft.Colors.WHITE, size=16),
                    ])
                ], alignment=ft.MainAxisAlignment.CENTER),
                
                ft.Divider(color=ft.Colors.WHITE24),
                
                ft.Container(
                    bgcolor=ft.Colors.WHITE, padding=15, border_radius=10, width=400,
                    content=ft.Column([
                        ft.Text(f"CLIENTE: {dados['fantasia']}", weight="bold", size=18, color=COR_TEXTO),
                        ft.Text(f"ROTA: {dados['rota']}", size=16, color=COR_PRIMARIA),
                        ft.Text(f"CIDADE: {dados['cidade']}", size=14),
                        ft.Divider(),
                        ft.Row([
                            ft.Text("PESO TOTAL:", weight="bold"),
                            ft.Text(dados['peso_bruto'], weight="bold", size=18)
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                    ])
                )
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
            
            page.snack_bar = ft.SnackBar(ft.Text(f"Volume {vol_id} auditado com sucesso!"), bgcolor="green")
        else:
            # Erro
            card_resultado_audit.bgcolor = COR_ERRO
            card_resultado_audit.content = ft.Column([
                ft.Icon(ft.Icons.GPP_BAD, color=ft.Colors.WHITE, size=80),
                ft.Text("ETIQUETA INVÁLIDA", color=ft.Colors.WHITE, size=30, weight="bold"),
                ft.Text(f"Leitura: {codigo_lido}", color=ft.Colors.WHITE, size=16),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
            page.snack_bar = ft.SnackBar(ft.Text("Pedido não encontrado!"), bgcolor="red")
            
        page.snack_bar.open = True
        page.update()

    # --- UI COMPONENTS ---
    def criar_header(titulo, mostrar_voltar=False):
        botoes = []
        if mostrar_voltar:
            botoes.append(ft.IconButton(ft.Icons.ARROW_BACK, tooltip="Voltar", on_click=lambda _: page.go("/")))
        return ft.AppBar(leading=botoes[0] if botoes else None, title=ft.Text(titulo, weight="bold"), center_title=True, bgcolor=COR_PRIMARIA, color=COR_SECUNDARIA)

    # LOGIN
    txt_user = ft.TextField(label="Matrícula", width=300, border_color=COR_PRIMARIA)
    txt_pass = ft.TextField(label="Senha", password=True, width=300, border_color=COR_PRIMARIA, can_reveal_password=True)
    def login(e):
        if txt_user.value == "admin" and txt_pass.value == "123": page.go("/selecao")
        else: mostrar_erro("Acesso Negado")

    view_login = ft.View("/", [
        ft.Container(content=ft.Column([
                ft.Image(src="logo_megag.png", width=200),
                ft.Text("LOGÍSTICA MEGA G", size=24, weight="bold", color=COR_PRIMARIA),
                ft.Divider(height=20, color="transparent"),
                txt_user, txt_pass, 
                ft.ElevatedButton("ENTRAR NA CONFERÊNCIA", on_click=login, width=300, height=50, bgcolor=COR_PRIMARIA, color=COR_SECUNDARIA),
                ft.Text("OU", size=12, color=ft.Colors.GREY),
                ft.OutlinedButton("MÓDULO DE AUDITORIA (QR)", on_click=lambda _: page.go("/auditoria"), width=300, height=50, style=ft.ButtonStyle(color=COR_PRIMARIA, side=ft.BorderSide(1, COR_PRIMARIA)))
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER), alignment=ft.alignment.center, padding=20, bgcolor=ft.Colors.WHITE, border_radius=20, shadow=ft.BoxShadow(spread_radius=1, blur_radius=15, color=ft.Colors.BLUE_GREY_100))
    ], vertical_alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, bgcolor=COR_FUNDO)

    # SELEÇÃO
    txt_pedido = ft.TextField(label="Nº do Pedido (Ex: 1002)", text_align="center", text_size=24, width=300, border_color=COR_PRIMARIA)
    view_selecao = ft.View("/selecao", [
        criar_header("Nova Conferência", True),
        ft.Container(padding=30, content=ft.Column([
            ft.Text("Digite o pedido para conferir:", size=18, color=COR_TEXTO),
            txt_pedido,
            ft.ElevatedButton("INICIAR", on_click=carregar_pedido, width=300, height=50, bgcolor=COR_PRIMARIA, color=COR_SECUNDARIA)
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER))
    ], bgcolor=COR_FUNDO)

    # SISTEMA
    lbl_cliente = ft.Text("...", size=20, weight="bold", color=COR_PRIMARIA)
    lbl_rota = ft.Text("...", size=16, color=ft.Colors.GREY_700)
    txt_bip = ft.TextField(label="BIPAR PRODUTO", autofocus=True, on_submit=processar_bipagem, text_size=18, border_color=COR_PRIMARIA)
    lista_itens = ft.ListView(expand=1, spacing=10, padding=10)
    btn_imprimir = ft.ElevatedButton("Aguardando...", disabled=True, on_click=gerar_pdf, bgcolor=ft.Colors.GREY, color=ft.Colors.WHITE, height=60)
    view_sistema = ft.View("/sistema", [
        criar_header("Conferindo...", True),
        ft.Container(padding=15, content=ft.Column([
            ft.Container(padding=15, bgcolor=ft.Colors.WHITE, border_radius=10, content=ft.Column([lbl_cliente, lbl_rota])),
            txt_bip,
            ft.Text("Itens:", weight="bold", color=COR_TEXTO),
            lista_itens,
            btn_imprimir
        ]))
    ], bgcolor=COR_FUNDO)

    # AUDITORIA
    txt_audit_qr = ft.TextField(label="BIPE O QR CODE (Ex: 1002-1)", autofocus=True, on_submit=processar_leitura_audit, text_align="center", text_size=20, border_color=COR_PRIMARIA)
    card_resultado_audit = ft.Container(padding=20, border_radius=15, alignment=ft.alignment.center, expand=True)
    view_auditoria = ft.View("/auditoria", [
        criar_header("Auditoria de Carga", True),
        ft.Container(padding=20, expand=True, content=ft.Column([
            ft.Text("Aponte o coletor para a etiqueta:", size=16, color=COR_TEXTO),
            txt_audit_qr,
            ft.Divider(),
            card_resultado_audit
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER))
    ], bgcolor=COR_FUNDO)

    def route_change(route):
        page.views.clear()
        page.views.append(view_login)
        if page.route == "/selecao": page.views.append(view_selecao)
        if page.route == "/sistema": page.views.append(view_sistema)
        if page.route == "/auditoria": page.views.append(view_auditoria)
        page.update()

    page.on_route_change = route_change
    page.go(page.route)

ft.app(target=main, view=ft.WEB_BROWSER, port=8550, assets_dir="assets")