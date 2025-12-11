# Sistema de Expedição e Conferência - Mega G Alimentos

Sistema mobile-first desenvolvido em Python com Flet para controle logístico, conferência de pedidos via código de barras e geração de etiquetas com QR Code para auditoria.

## 🚀 Funcionalidades

* **Login Seguro:** Autenticação de usuário.
* **Conferência de Pedidos:** Validação de itens bipados contra o pedido original.
* **Geração de Etiquetas (PDF):**
    * Gera etiquetas automaticamente ao finalizar a conferência.
    * Suporte a múltiplos volumes (ex: Volume 1/3, 2/3).
    * QR Code integrado contendo `ID_PEDIDO-VOLUME`.
* **Módulo de Auditoria:**
    * Leitura do QR Code da etiqueta para validação de saída.
    * Feedback visual de "Liberado" ou "Erro".
* **Identidade Visual:** Personalizado com as cores e logo da Mega G Alimentos.

## 🛠️ Tecnologias Utilizadas

* [Python 3](https://www.python.org/)
* [Flet](https://flet.dev/) (Interface Gráfica / Web & Mobile)
* [ReportLab](https://www.reportlab.com/) (Geração de PDFs e QR Codes)

## 📂 Estrutura do Projeto

```text
Conferencia Logistica/
├── assets/
│   └── logo_megag.png    # Logo da empresa (obrigatório)
├── sis_conf.py           # Código fonte principal
├── requirements.txt      # Dependências do projeto
└── README.md             # Documentação