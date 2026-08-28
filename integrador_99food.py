import tkinter as tk
from tkinter import messagebox
import fdb
import os
import sys
import configparser


class Integrador99Food:

    def __init__(self, root):

        self.root = root

        self.root.title("Integrador Geral")
        self.root.geometry("650x520")
        self.root.resizable(False, False)

        self.conexao = None
        self.nome_empresa = ""
        self.novo_id = None

        # Fechar a conexão ao fechar o programa
        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.fechar_programa
        )

        self.criar_tela_conexao()

    # ==========================================================
    # DIRETÓRIO DO PROGRAMA
    # ==========================================================

    def diretorio_programa(self):

        if getattr(sys, "frozen", False):

            # Quando estiver rodando como EXE
            return os.path.dirname(
                sys.executable
            )

        else:

            # Quando estiver rodando como .py
            return os.path.dirname(
                os.path.abspath(__file__)
            )

    # ==========================================================
    # CARREGAR CREDENCIAIS (fora do repositório / não versionado)
    # ==========================================================

    def carregar_credenciais_99food(self):

        diretorio = self.diretorio_programa()

        caminho_ini = os.path.join(
            diretorio,
            "config",
            "credenciais_99food.ini"
        )

        if not os.path.isfile(caminho_ini):

            raise Exception(
                "Arquivo de credenciais não encontrado:\n"
                f"{caminho_ini}\n\n"
                "Copie 'config/credenciais_99food.example.ini' para "
                "'config/credenciais_99food.ini' e preencha com os "
                "valores reais (esse arquivo não deve ser commitado "
                "no Git)."
            )

        config = configparser.ConfigParser()
        config.read(caminho_ini, encoding="utf-8")

        try:
            secao = config["99FOOD"]

            return {
                "AUTH": secao["auth"],
                "EXPIRA_AUTH": secao["expira_auth"],
                "CLIENT_ID": secao["client_id"],
                "CLIENT_SECRET": secao["client_secret"],
                "WEBHOOK": secao["webhook"],
            }

        except KeyError as chave_faltando:

            raise Exception(
                "O arquivo credenciais_99food.ini está incompleto.\n"
                f"Chave faltando: {chave_faltando}"
            )

    # ==========================================================
    # FECHAR PROGRAMA
    # ==========================================================

    def fechar_programa(self):

        try:

            if self.conexao:
                self.conexao.close()

        except Exception:
            pass

        self.root.destroy()

    # ==========================================================
    # LIMPAR TELA
    # ==========================================================

    def limpar_tela(self):

        for widget in self.root.winfo_children():
            widget.destroy()

    # ==========================================================
    # TELA DE CONEXÃO
    # ==========================================================

    def criar_tela_conexao(self):

        self.limpar_tela()

        titulo = tk.Label(
            self.root,
            text="Integrador Geral",
            font=("Arial", 20, "bold")
        )

        titulo.pack(pady=25)

        frame = tk.Frame(self.root)

        frame.pack(
            padx=40,
            fill="x"
        )

        # ------------------------------------------------------
        # BANCO
        # ------------------------------------------------------

        tk.Label(
            frame,
            text="Caminho do banco Firebird:"
        ).grid(
            row=0,
            column=0,
            sticky="w",
            pady=5
        )

        self.entry_banco = tk.Entry(
            frame,
            width=65
        )

        self.entry_banco.grid(
            row=1,
            column=0,
            sticky="we"
        )

        self.entry_banco.insert(
            0,
            r"C:\GOURMET\DADOS\GOURMET.FDB"
        )

        # ------------------------------------------------------
        # USUÁRIO
        # ------------------------------------------------------

        tk.Label(
            frame,
            text="Usuário:"
        ).grid(
            row=2,
            column=0,
            sticky="w",
            pady=(15, 5)
        )

        self.entry_usuario = tk.Entry(
            frame,
            width=65
        )

        self.entry_usuario.grid(
            row=3,
            column=0,
            sticky="we"
        )

        self.entry_usuario.insert(
            0,
            "SYSDBA"
        )

        # ------------------------------------------------------
        # SENHA
        # ------------------------------------------------------

        tk.Label(
            frame,
            text="Senha:"
        ).grid(
            row=4,
            column=0,
            sticky="w",
            pady=(15, 5)
        )

        self.entry_senha = tk.Entry(
            frame,
            width=65,
            show="*"
        )

        self.entry_senha.grid(
            row=5,
            column=0,
            sticky="we"
        )

        # ------------------------------------------------------
        # BOTÃO
        # ------------------------------------------------------

        botao = tk.Button(
            self.root,
            text="TESTAR CONEXÃO",
            width=25,
            height=2,
            command=self.testar_conexao
        )

        botao.pack(pady=30)

        self.label_status = tk.Label(
            self.root,
            text="Aguardando conexão...",
            font=("Arial", 10)
        )

        self.label_status.pack()

    # ==========================================================
    # CONECTAR AO FIREBIRD
    # ==========================================================

    def testar_conexao(self):

        banco = self.entry_banco.get().strip()
        usuario = self.entry_usuario.get().strip()
        senha = self.entry_senha.get()

        if not banco:

            messagebox.showwarning(
                "Atenção",
                "Informe o caminho do banco de dados."
            )

            return

        if not usuario:

            messagebox.showwarning(
                "Atenção",
                "Informe o usuário do Firebird."
            )

            return

        try:

            self.label_status.config(
                text="Conectando..."
            )

            self.root.update()

            self.conexao = fdb.connect(
                dsn=banco,
                user=usuario,
                password=senha,
                charset="WIN1252"
            )

            cursor = self.conexao.cursor()

            cursor.execute("""
                SELECT EMPDESCR
                FROM EMPRESAS
            """)

            resultado = cursor.fetchone()

            cursor.close()

            if resultado and resultado[0] is not None:

                self.nome_empresa = str(
                    resultado[0]
                ).strip()

            else:

                self.nome_empresa = ""

            self.label_status.config(
                text="Conectado com sucesso!"
            )

            messagebox.showinfo(
                "Conexão realizada",
                "Banco conectado com sucesso!\n\n"
                f"Empresa encontrada:\n{self.nome_empresa}"
            )

            self.tela_escolha_integracao()

        except Exception as erro:

            self.conexao = None

            self.label_status.config(
                text="Falha na conexão."
            )

            messagebox.showerror(
                "Erro de conexão",
                "Não foi possível conectar ao banco.\n\n"
                f"Erro:\n{erro}"
            )


    # tela de escolha da integração

    def tela_escolha_integracao(self):

        self.limpar_tela()

        titulo = tk.Label(
            self.root,
            text="Escolha a integração",
            font=("Arial", 20, "bold")
        )

        titulo.pack(pady=30)

        label_empresa = tk.Label(
            self.root,
            text=f"Conectado: {self.nome_empresa}",
            font=("Arial", 10),
            fg="gray"
        )

        label_empresa.pack(pady=(0, 15))

        frame = tk.Frame(self.root)

        frame.pack(pady=10)

        botao_99food = tk.Button(
            frame, 
            text="99Food",
            width=25,
            height=2,
            command=self.tela_configuracao
        )

        botao_99food.pack(pady=8)

        botao_cardapioweb = tk.Button(
            frame, 
            text="CardapioWeb",
            width=25, 
            height=2,
            command=self.tela_configuracao_cardapioweb
        )

        botao_cardapioweb.pack(pady=8)

        botao_ifood = tk.Button(
            frame, 
            text="iFood (em breve)",
            width=25,
            height=2,
            state="disabled"
        )

        botao_ifood.pack(pady=8)

        botao_neemo = tk.Button(
            frame, 
            text="Neemo (em breve)",
            width=25,
            height=2,
            state="disabled"
        )

        botao_neemo.pack(pady=8)

    # integrações ainda não implementadas

    def integracao_nao_implementada(self):
        messagebox.showinfo(
            "Em breve",
            "Essa integração ainda não foi implementada."
        )

    # ==========================================================
    # TELA DE CONFIGURAÇÃO DA LOJA
    # ==========================================================

    def tela_configuracao(self):

        self.limpar_tela()

        titulo = tk.Label(
            self.root,
            text="Configuração da Loja 99Food",
            font=("Arial", 18, "bold")
        )

        titulo.pack(pady=25)

        frame = tk.Frame(self.root)

        frame.pack(
            padx=40,
            fill="x"
        )

        # ------------------------------------------------------
        # NOME DA LOJA
        # ------------------------------------------------------

        tk.Label(
            frame,
            text="Nome da loja:"
        ).grid(
            row=0,
            column=0,
            sticky="w",
            pady=5
        )

        self.entry_loja = tk.Entry(
            frame,
            width=65
        )

        self.entry_loja.grid(
            row=1,
            column=0,
            sticky="we"
        )

        self.entry_loja.insert(
            0,
            f"{self.nome_empresa} 99FOOD"
        )

        # ------------------------------------------------------
        # FUNCIONÁRIO
        # ------------------------------------------------------

        tk.Label(
            frame,
            text="Código do funcionário:"
        ).grid(
            row=2,
            column=0,
            sticky="w",
            pady=(20, 5)
        )

        self.entry_funcionario = tk.Entry(
            frame,
            width=65
        )

        self.entry_funcionario.grid(
            row=3,
            column=0,
            sticky="we"
        )

        # ------------------------------------------------------
        # FORNECEDOR
        # ------------------------------------------------------

        tk.Label(
            frame,
            text="ID do fornecedor:"
        ).grid(
            row=4,
            column=0,
            sticky="w",
            pady=(20, 5)
        )

        self.entry_fornecedor = tk.Entry(
            frame,
            width=65
        )

        self.entry_fornecedor.grid(
            row=5,
            column=0,
            sticky="we"
        )

        # ------------------------------------------------------
        # BOTÃO
        # ------------------------------------------------------


        frame_botoes = tk.Frame(self.root)

        frame_botoes.pack(pady=20)

        botao_voltar = tk.Button(
            frame_botoes,
            text="← Voltar",
            width=18,
            height=2,
            command=self.tela_escolha_integracao
        )

        botao_voltar.pack(
            side="left",
            padx=10
        )

        botao = tk.Button(
            frame_botoes,
            text="Continuar",
            width=18,
            height=2,
            command=self.preparar_insert
        )

        botao.pack(
            side="left",
            padx=10
        )


    # ==========================================================
    # BUSCAR PRÓXIMO ID
    # ==========================================================

    def tela_configuracao_cardapioweb(self):

        self.limpar_tela()

        titulo = tk.Label(
            self.root,
            text="Configuração da Loja CardapioWeb",
            font=("Arial",
            18, "bold")
        )

        titulo.pack(pady=25)

        frame = tk.Frame(self.root)

        frame.pack(
            padx=40,
            fill="x"
        )

        # nome da loja

        tk.Label(
            frame, 
            text="Nome da loja:"
        ).grid(
            row=0, 
            column=0,
            sticky="w",
            pady=5
        )

        self.entry_loja_cardapioweb = tk.Entry(
            frame, 
            width=65
        )

        self.entry_loja_cardapioweb.grid(
            row=1,
            column=0,
            sticky="we"
        )

        self.entry_loja_cardapioweb.insert(
            0,
            f"{self.nome_empresa} CARDAPIOWEB"
        )

        # código de integração

        tk.Label(
            frame, 
            text="Código de integração:"
        ).grid(
            row=2,
            column=0,
            sticky="w",
            pady=(20, 5)
        )

        tk.Label(
            frame, 
            text="(disponível em: Configurações > Integração > API, no site da loja)",
            font=("Arial", 8),
            fg="gray"
        ).grid(
            row=3,
            column=0,
            sticky="w"
        )

        self.entry_codigo_integracao = tk.Entry(
            frame, 
            width=65
        )

        self.entry_codigo_integracao.grid(
            row=4, 
            column=0,
            sticky="we",
            pady=(5, 0)
        )

        # botões

        frame_botoes = tk.Frame(self.root)

        frame_botoes.pack(pady=35)

        botao_voltar = tk.Button(
            frame_botoes, 
            text="Voltar",
            width=18,
            height=2,
            command=self.tela_escolha_integracao
        )

        botao_voltar.pack(
            side="left",
            padx=10
        )

        botao = tk.Button(
            frame_botoes,
            text="CONTINUAR",
            width=18, 
            height=2,
            command=self.preparar_insert_cardapioweb
        )

        botao.pack(
            side="left",
            padx=10
        )


    def verificar_integracao_ativa(self, cli_webservice):

        cursor = self.conexao.cursor()

        try:

            cursor.execute(
                """
                SELECT ID, NOME_LOJA_WEB 
                FROM CONFIG_PEDIDOSWEB
                WHERE CLI_WEBSERVICE = ?
                AND ATIVADO = 'S'
                """,
                (cli_webservice,)
            )

            resultado = cursor.fetchone()

            if resultado:

                return {
                    "id": resultado[0],
                    "nome_loja": resultado[1]
                }

            return None

        finally:

            cursor.close()


    def buscar_proximo_id(self):

        cursor = self.conexao.cursor()

        try:

            cursor.execute("""
                SELECT MAX(ID)
                FROM CONFIG_PEDIDOSWEB
            """)

            resultado = cursor.fetchone()

            if not resultado or resultado[0] is None:

                return 1

            return int(resultado[0]) + 1

        finally:

            cursor.close()

    # ==========================================================
    # ESCAPAR APOSTROFE PARA SQL
    # ==========================================================

    def escapar_sql(self, texto):

        return str(texto).replace(
            "'",
            "''"
        )

    # ==========================================================
    # PREPARAR INSERT DA CONFIGURAÇÃO
    # ==========================================================

    def preparar_insert_cardapioweb(self):

        nome_loja = self.entry_loja_cardapioweb.get().strip()
        codigo_integracao = self.entry_codigo_integracao.get().strip()


        if not nome_loja:

            messagebox.showwarning(
                "Atenção",
                "Informe o nome da loja."
            )

            return

        if not codigo_integracao:

            messagebox.showwarning(
                "Atenção",
                "Informe o código de integração."
            )

            return

        integracao_existente = self.verificar_integracao_ativa(
            "CARDAPIOWEB"
        )

        if integracao_existente:

            continuar = messagebox.askyesno(
                "Integração já existe",

                "Já existe uma integração CardapioWeb ativa "
                "para esta empresa:\n\n"

                f"ID: {integracao_existente['id']}\n"
                f"Loja: {integracao_existente['nome_loja']}\n\n"

                "Deseja criar uma nova mesmo assim?"
            )

            if not continuar:
                return

        # verificar sql

        diretorio = self.diretorio_programa()

        caminho_sql = os.path.join(
            diretorio,
            "scripts",
            "config_cardapioweb.sql"
        )

        if not os.path.isfile(caminho_sql):

            messagebox.showerror(
                "Arquivo não encontrado",
                "O arquivo config_cardapioweb.sql não foi encontrado. \n\n"
                f"Local esperado:\n{caminho_sql}"
            )

            return

        try:

            self.novo_id = self.buscar_proximo_id()

            mensagem = (
                "Confira os dados antes de continuar:\n\n"

                f"ID da configuração: {self.novo_id}\n\n"
                f"Nome da loja: {nome_loja}\n"
                f"Código de integração: {codigo_integracao}\n\n"

                "Deseja criar a configuração?"
            )

            resposta = messagebox.askyesno(
                "Confirmar integração",
                mensagem
            )

            if resposta:

                self.executar_script_config_cardapioweb()

        except Exception as erro:

            messagebox.showerror(
                "Erro",
                "Não foi possível preparar a configuração.\n\n"
                f"Erro:\n{erro}"
            )

    def preparar_insert(self):

        nome_loja = self.entry_loja.get().strip()
        funcionario = self.entry_funcionario.get().strip()
        fornecedor = self.entry_fornecedor.get().strip()

        # ------------------------------------------------------
        # VALIDAR
        # ------------------------------------------------------

        if not nome_loja:

            messagebox.showwarning(
                "Atenção",
                "Informe o nome da loja."
            )

            return

        if not funcionario:

            messagebox.showwarning(
                "Atenção",
                "Informe o código do funcionário."
            )

            return

        if not fornecedor:

            messagebox.showwarning(
                "Atenção",
                "Informe o ID do fornecedor."
            )

            return

        integracao_existente = self.verificar_integracao_ativa(
            "99FOOD"
        )

        if integracao_existente:

            continuar = messagebox.askyesno(
                "Integração já existe",

                "Já existe uma integração 99food ativa "
                "para esta empresa:\n\n"

                f"ID: {integracao_existente['id']}\n"
                f"Loja: {integracao_existente['nome_loja']}\n\n"

                "Deseja criar uma nova mesmo assim?"
            )

            if not continuar:
                return

        # ------------------------------------------------------
        # VERIFICAR SQL
        # ------------------------------------------------------

        diretorio = self.diretorio_programa()

        caminho_sql = os.path.join(
            diretorio,
            "scripts",
            "config_99food.sql"
        )

        if not os.path.isfile(caminho_sql):

            messagebox.showerror(
                "Arquivo não encontrado",
                "O arquivo config_99food.sql não foi encontrado.\n\n"
                f"Local esperado:\n{caminho_sql}"
            )

            return

        try:

            self.novo_id = self.buscar_proximo_id()

            mensagem = (
                "Confira os dados antes de continuar:\n\n"

                f"ID da configuração: {self.novo_id}\n\n"
                f"Nome da loja: {nome_loja}\n"
                f"Funcionário: {funcionario}\n"
                f"ID fornecedor: {fornecedor}\n\n"

                "Deseja criar a configuração?"
            )

            resposta = messagebox.askyesno(
                "Confirmar configuração",
                mensagem
            )

            if resposta:

                self.executar_script_config()

        except Exception as erro:

            messagebox.showerror(
                "Erro",
                "Não foi possível preparar a configuração.\n\n"
                f"Erro:\n{erro}"
            )

    # ==========================================================
    # EXECUTAR SQL
    # ==========================================================

    def executar_script_config_cardapioweb(self):

        cursor = None 

        try:

            diretorio = self.diretorio_programa()

            caminho_sql = os.path.join(
                diretorio,
                "scripts",
                "config_cardapioweb.sql"
            )

            with open(
                caminho_sql,
                "r",
                encoding="utf-8"
            ) as arquivo:

                sql = arquivo.read()

            # dados

            nome_loja = self.escapar_sql(
                self.entry_loja_cardapioweb.get().strip()
            )

            codigo_integracao = self.escapar_sql(
                self.entry_codigo_integracao.get().strip()
            )

            # substituindo marcadores

            sql = sql.replace(
                "{{ID}}",
                str(self.novo_id)
            )

            sql = sql.replace(
                "{{NOME_LOJA_WEB}}",
                nome_loja
            )

            sql = sql.replace(
                "{{CODIGO_INTEGRACAO}}",
                codigo_integracao
            )

            # verifica se sobrou marcador 

            marcadores = [
                "{{ID}}",
                "{{NOME_LOJA_WEB}}",
                "{{CODIGO_INTEGRACAO}}"
            ]

            for marcador in marcadores:

                if marcador in sql:

                    raise Exception(
                        f"O marcador {marcador}"
                        "não foi substituído."
                    )

            # executar

            cursor = self.conexao.cursor()

            cursor.execute(sql)

            self.conexao.commit()

            cursor.close()
            cursor = None 

            # sucesso

            messagebox.showinfo(
                "Sucesso",
                "Configuração CardapioWeb criada com sucesso!\n\n"
                f"ID: {self.novo_id}\n"
                f"Loja: {self.entry_loja_cardapioweb.get().strip()}"
            )

            self.nome_loja_configurada_cardapioweb = (
                self.entry_loja_cardapioweb.get().strip()
            )

            self.tela_pagamentos_cardapioweb()

        except Exception as erro:

            try:

                self.conexao.rollback()

            except Exception:
                    pass

            if cursor:

                try:
                    cursor.close()

                except Exception:
                    pass

            messagebox.showerror(
                "Erro ao criar configuração",
                "O INSERT não foi realizado.\n\n"
                "A transação foi cancelada.\n\n"
                f"Erro: \n{erro}"
            )

    def executar_script_config(self):

        cursor = None

        try:

            diretorio = self.diretorio_programa()

            caminho_sql = os.path.join(
                diretorio,
                "scripts",
                "config_99food.sql"
            )

            # --------------------------------------------------
            # LER ARQUIVO
            # --------------------------------------------------

            with open(
                caminho_sql,
                "r",
                encoding="utf-8"
            ) as arquivo:

                sql = arquivo.read()

            # --------------------------------------------------
            # CREDENCIAIS (arquivo local, fora do Git)
            # --------------------------------------------------

            credenciais = self.carregar_credenciais_99food()

            for chave, valor in credenciais.items():

                sql = sql.replace(
                    "{{" + chave + "}}",
                    self.escapar_sql(valor)
                )

            # --------------------------------------------------
            # DADOS
            # --------------------------------------------------

            nome_loja = self.escapar_sql(
                self.entry_loja.get().strip()
            )

            funcionario = self.escapar_sql(
                self.entry_funcionario.get().strip()
            )

            fornecedor = self.escapar_sql(
                self.entry_fornecedor.get().strip()
            )

            # --------------------------------------------------
            # SUBSTITUIR MARCADORES
            # --------------------------------------------------

            sql = sql.replace(
                "{{ID}}",
                str(self.novo_id)
            )

            sql = sql.replace(
                "{{FUNC_WEB}}",
                funcionario
            )

            sql = sql.replace(
                "{{IDFORNECEDOR}}",
                fornecedor
            )

            sql = sql.replace(
                "{{NOME_LOJA_WEB}}",
                nome_loja
            )

            # --------------------------------------------------
            # VERIFICAR SE SOBROU MARCADOR
            # --------------------------------------------------

            marcadores = [
                "{{ID}}",
                "{{FUNC_WEB}}",
                "{{IDFORNECEDOR}}",
                "{{NOME_LOJA_WEB}}",
                "{{AUTH}}",
                "{{EXPIRA_AUTH}}",
                "{{CLIENT_ID}}",
                "{{CLIENT_SECRET}}",
                "{{WEBHOOK}}"
            ]

            for marcador in marcadores:

                if marcador in sql:

                    raise Exception(
                        f"O marcador {marcador} "
                        "não foi substituído."
                    )

            # --------------------------------------------------
            # EXECUTAR
            # --------------------------------------------------

            cursor = self.conexao.cursor()

            cursor.execute(sql)

            # --------------------------------------------------
            # COMMIT
            # --------------------------------------------------

            self.conexao.commit()

            cursor.close()
            cursor = None

            # --------------------------------------------------
            # SUCESSO
            # --------------------------------------------------

            messagebox.showinfo(
                "Sucesso",
                "Configuração 99Food criada com sucesso!\n\n"
                f"ID: {self.novo_id}\n"
                f"Loja: {self.entry_loja.get().strip()}\n\n"
                "Agora vamos configurar os pagamentos."
            )

            self.nome_loja_configurada = self.entry_loja.get().strip()

            self.tela_pagamentos()

        except Exception as erro:

            # --------------------------------------------------
            # ROLLBACK
            # --------------------------------------------------

            try:

                self.conexao.rollback()

            except Exception:
                pass

            if cursor:

                try:
                    cursor.close()

                except Exception:
                    pass

            messagebox.showerror(
                "Erro ao criar configuração",
                "O INSERT não foi realizado.\n\n"
                "A transação foi cancelada.\n\n"
                f"Erro:\n{erro}"
            )

    # ==========================================================
    # TELA DOS PAGAMENTOS
    # ==========================================================

    def tela_pagamentos_cardapioweb(self):

        self.limpar_tela()

        titulo = tk.Label(
            self.root,
            text="Configuração dos Pagamentos CardapioWeb",
            font=("Arial", 18, "bold")
        )

        titulo.pack(pady=18)

        frame = tk.Frame(self.root)

        frame.pack(
            padx=40,
            fill="x"
        )

        campos_pagamentos = [
            ("PIX:", "entry_pix_cw"),
            ("Vale Refeição:", "entry_vale_refeicao_cw"),
            ("Cartão de Crédito offline:", "entry_cartao_credito_cw"),
            ("Cartão de débito offline:", "entry_cartao_debito_cw"),
            ("Vale alimentação offline:", "entry_vale_alimentacao_cw"),
            ("PicPay:", "entry_picpay_cw")
        ]

        for indice, (rotulo, nome_atributo) in enumerate(campos_pagamentos):

            linha_label = indice * 2 
            linha_entry = linha_label + 1

            tk.Label(
                frame, 
                text=rotulo
            ).grid(
                row=linha_label,
                column=0,
                sticky="w",
                pady=(7, 2)
            )

            entry = tk.Entry(
                frame, 
                width=55
            )

            entry.grid(
                row=linha_entry,
                column=0,
                sticky="we"
            )

            setattr(self, nome_atributo, entry)

        botao = tk.Button(
            self.root,
            text="CRIAR PAGAMENTOS",
            width=25,
            height=2,
            command=self.criar_pagamentos_cardapioweb
        )

        botao.pack(pady=18)

    # pagamentos cardapioweb

    def criar_pagamentos_cardapioweb(self):

        pix = self.entry_pix_cw.get().strip()
        vale_refeicao = self.entry_vale_refeicao_cw.get().strip()
        cartao_credito = self.entry_cartao_credito_cw.get().strip()
        cartao_debito = self.entry_cartao_debito_cw.get().strip()
        vale_alimentacao = self.entry_vale_alimentacao_cw.get().strip()
        picpay = self.entry_picpay_cw.get().strip()

        # validar campos

        campos = [
            ("PIX", pix),
            ("Vale refeição", vale_refeicao),
            ("Cartão de crédito offline", cartao_credito),
            ("Cartão de débito offline", cartao_debito),
            ("Vale alimentação offline", vale_alimentacao),
            ("PicPay", picpay)
        ]

        for nome, valor in campos:

            if not valor:

                messagebox.showwarning(
                    "Atenção",
                    "Informe o código para:\n\n"
                    f"{nome}"
                )

                return


        # verificar arquivo SQL

        diretorio = self.diretorio_programa()

        caminho_sql = os.path.join(
            diretorio, 
            "scripts",
            "pagamentos_cardapioweb.sql"
        )

        if not os.path.isfile(caminho_sql):

            messagebox.showerror(
                "Arquivo não encontrado",
                "O arquivo pagamentos_cardapioweb.sql "
                "não foi encontrado.\n\n"
                f"Local esperado:\n{caminho_sql}"
            )

            return

        # confirmação 

        mensagem = (
            "Confira os códigos dos pagamentos:\n\n"

            f"PIX: {pix}\n"
            f"Vale refeição: {vale_refeicao}\n"
            f"Cartão de crédito offline: {cartao_credito}\n"
            f"Cartão de débito offline: {cartao_debito}\n"
            f"Vale alimentação: {vale_alimentacao}\n"
            f"PicPay: {picpay}\n"

            "Deseja criar os pagamentos?"
        )

        resposta = messagebox.askyesno(
            "Confirmar pagamentos",
            mensagem
        )

        if not resposta:
            return

        cursor = None

        try:

            with open(
                caminho_sql,
                "r",
                encoding="utf-8"
            ) as arquivo:

                sql = arquivo.read()

            # escapar valores

            pix = self.escapar_sql(pix)
            vale_refeicao = self.escapar_sql(vale_refeicao)
            cartao_credito = self.escapar_sql(cartao_credito)
            cartao_debito = self.escapar_sql(cartao_debito)
            vale_alimentacao = self.escapar_sql(vale_alimentacao)
            picpay = self.escapar_sql(picpay)

            #substituir marcadores 

            sql = sql.replace("{{PIX}}", pix)
            sql = sql.replace("{{VALE_REFEICAO}}", vale_refeicao)
            sql = sql.replace("{{CARTAO_CREDITO}}", cartao_credito)
            sql = sql.replace("{{CARTAO_DEBITO}}", cartao_debito)
            sql = sql.replace("{{VALE_ALIMENTACAO}}", vale_alimentacao)
            sql = sql.replace("{{PICPAY}}", picpay)

            # verificar marcardores não substituídos 

            marcadores = [
                "{{PIX}}",
                "{{VALE_REFEICAO}}",
                "{{CARTAO_CREDITO}}",
                "{{CARTAO_DEBITO}}",
                "{{VALE_ALIMENTACAO}}",
                "{{PICPAY}}"
            ]

            for marcador in marcadores:

                if marcador in sql:

                    raise Exception(
                        f"O marcador: {marcador}"
                        "não foi substituído."
                    )


            # separar os inserts

            comandos = [
                comando.strip()
                for comando in sql.split(";")
                if comando.strip()
            ]

            if len(comandos) != 6:

                raise Exception(
                    "O arquivo pagamentos_cardapioweb.sql "
                    f"deveria conter 6 comandos SQL, "
                    f"mas foram encontrados {len(comandos)}."
                )

            # executar 

            cursor = self.conexao.cursor()

            for comando in comandos:

                cursor.execute(comando)

            # commit

            self.conexao.commit()

            cursor.close()
            cursor = None

            # sucesso

            nome_loja = self.nome_loja_configurada_cardapioweb

            messagebox.showinfo(
                "Integração criada",

                "A integração CardapioWeb foi criada "
                "com sucesso!\n\n"

                f"ID da configuração: {self.novo_id}\n"
                f"Nome da loja: {nome_loja}\n\n"

                "Os 6 pagamentos também foram "
                "configurados."
            )

            self.tela_escolha_integracao()

        except Exception as erro:

            # rollback

            try:

                self.conexao.rollback()

            except Exception:
                pass

            if cursor:

                try:
                    cursor.close()

                except Exception:
                    pass

            messagebox.showerror(
                "Erro ao criar pagamentos",

                "Os pagamentos NÃO foram criados.\n\n"

                "A transação foi cancelada.\n\n"

                f"Erro:\n{erro}"
            )




    # pagamentos 99food

    def tela_pagamentos(self):

        self.limpar_tela()

        titulo = tk.Label(
            self.root,
            text="Configuração dos Pagamentos 99Food",
            font=("Arial", 18, "bold")
        )

        titulo.pack(pady=18)

        frame = tk.Frame(self.root)

        frame.pack(
            padx=40,
            fill="x"
        )

        # ------------------------------------------------------
        # CARTÃO OFFLINE
        # ------------------------------------------------------

        tk.Label(
            frame,
            text="Pagamento cartão offline:"
        ).grid(
            row=0,
            column=0,
            sticky="w",
            pady=2
        )

        self.entry_cartao_offline = tk.Entry(
            frame,
            width=55
        )

        self.entry_cartao_offline.grid(
            row=1,
            column=0,
            sticky="we"
        )

        # ------------------------------------------------------
        # DINHEIRO
        # ------------------------------------------------------

        tk.Label(
            frame,
            text="Pagamento dinheiro loja:"
        ).grid(
            row=2,
            column=0,
            sticky="w",
            pady=(7, 2)
        )

        self.entry_dinheiro = tk.Entry(
            frame,
            width=55
        )

        self.entry_dinheiro.grid(
            row=3,
            column=0,
            sticky="we"
        )

        # ------------------------------------------------------
        # CARTÃO ONLINE
        # ------------------------------------------------------

        tk.Label(
            frame,
            text="Pagamento cartão online:"
        ).grid(
            row=4,
            column=0,
            sticky="w",
            pady=(7, 2)
        )

        self.entry_cartao_online = tk.Entry(
            frame,
            width=55
        )

        self.entry_cartao_online.grid(
            row=5,
            column=0,
            sticky="we"
        )

        # ------------------------------------------------------
        # PAYPAY
        # ------------------------------------------------------

        tk.Label(
            frame,
            text="Pagamento PayPay online:"
        ).grid(
            row=6,
            column=0,
            sticky="w",
            pady=(7, 2)
        )

        self.entry_paypay = tk.Entry(
            frame,
            width=55
        )

        self.entry_paypay.grid(
            row=7,
            column=0,
            sticky="we"
        )

        # ------------------------------------------------------
        # CARTEIRA
        # ------------------------------------------------------

        tk.Label(
            frame,
            text="Pagamento carteira online:"
        ).grid(
            row=8,
            column=0,
            sticky="w",
            pady=(7, 2)
        )

        self.entry_carteira = tk.Entry(
            frame,
            width=55
        )

        self.entry_carteira.grid(
            row=9,
            column=0,
            sticky="we"
        )

        # ------------------------------------------------------
        # VOUCHER
        # ------------------------------------------------------

        tk.Label(
            frame,
            text="Pagamento Voucher / desconto 99Food:"
        ).grid(
            row=10,
            column=0,
            sticky="w",
            pady=(7, 2)
        )

        self.entry_voucher = tk.Entry(
            frame,
            width=55
        )

        self.entry_voucher.grid(
            row=11,
            column=0,
            sticky="we"
        )

        # ------------------------------------------------------
        # BOTÃO
        # ------------------------------------------------------

        botao = tk.Button(
            self.root,
            text="CRIAR PAGAMENTOS",
            width=25,
            height=2,
            command=self.criar_pagamentos
        )

        botao.pack(pady=18)

    # ==========================================================
    # CRIAR PAGAMENTOS
    # ==========================================================

    def criar_pagamentos(self):

        cartao_offline = self.entry_cartao_offline.get().strip()
        dinheiro = self.entry_dinheiro.get().strip()
        cartao_online = self.entry_cartao_online.get().strip()
        paypay = self.entry_paypay.get().strip()
        carteira = self.entry_carteira.get().strip()
        voucher = self.entry_voucher.get().strip()

        # ======================================================
        # VALIDAR TODOS OS CAMPOS
        # ======================================================

        campos = [
            (
                "Pagamento cartão offline",
                cartao_offline
            ),
            (
                "Pagamento dinheiro loja",
                dinheiro
            ),
            (
                "Pagamento cartão online",
                cartao_online
            ),
            (
                "Pagamento PayPay online",
                paypay
            ),
            (
                "Pagamento carteira online",
                carteira
            ),
            (
                "Pagamento Voucher / desconto 99Food",
                voucher
            )
        ]

        for nome, valor in campos:

            if not valor:

                messagebox.showwarning(
                    "Atenção",
                    "Informe o código para:\n\n"
                    f"{nome}"
                )

                return

        # ======================================================
        # VERIFICAR ARQUIVO SQL
        # ======================================================

        diretorio = self.diretorio_programa()

        caminho_sql = os.path.join(
            diretorio,
            "scripts",
            "pagamentos_99food.sql"
        )

        if not os.path.isfile(caminho_sql):

            messagebox.showerror(
                "Arquivo não encontrado",
                "O arquivo pagamentos_99food.sql "
                "não foi encontrado.\n\n"
                f"Local esperado:\n{caminho_sql}"
            )

            return

        # ======================================================
        # CONFIRMAÇÃO
        # ======================================================

        mensagem = (
            "Confira os códigos dos pagamentos:\n\n"

            f"Cartão offline: {cartao_offline}\n"
            f"Dinheiro: {dinheiro}\n"
            f"Cartão online: {cartao_online}\n"
            f"PayPay: {paypay}\n"
            f"Carteira: {carteira}\n"
            f"Voucher 99Food: {voucher}\n\n"

            "Deseja criar os pagamentos?"
        )

        resposta = messagebox.askyesno(
            "Confirmar pagamentos",
            mensagem
        )

        if not resposta:
            return

        cursor = None

        try:

            # ==================================================
            # LER SQL
            # ==================================================

            with open(
                caminho_sql,
                "r",
                encoding="utf-8"
            ) as arquivo:

                sql = arquivo.read()

            # ==================================================
            # ESCAPAR VALORES
            # ==================================================

            cartao_offline = self.escapar_sql(
                cartao_offline
            )

            dinheiro = self.escapar_sql(
                dinheiro
            )

            cartao_online = self.escapar_sql(
                cartao_online
            )

            paypay = self.escapar_sql(
                paypay
            )

            carteira = self.escapar_sql(
                carteira
            )

            voucher = self.escapar_sql(
                voucher
            )

            # ==================================================
            # SUBSTITUIR MARCADORES
            # ==================================================

            sql = sql.replace(
                "{{CARTAO_OFFLINE}}",
                cartao_offline
            )

            sql = sql.replace(
                "{{DINHEIRO}}",
                dinheiro
            )

            sql = sql.replace(
                "{{CARTAO_ONLINE}}",
                cartao_online
            )

            sql = sql.replace(
                "{{PAYPAY}}",
                paypay
            )

            sql = sql.replace(
                "{{CARTEIRA}}",
                carteira
            )

            sql = sql.replace(
                "{{VOUCHER}}",
                voucher
            )

            # ==================================================
            # VERIFICAR MARCADORES NÃO SUBSTITUÍDOS
            # ==================================================

            marcadores = [
                "{{CARTAO_OFFLINE}}",
                "{{DINHEIRO}}",
                "{{CARTAO_ONLINE}}",
                "{{PAYPAY}}",
                "{{CARTEIRA}}",
                "{{VOUCHER}}"
            ]

            for marcador in marcadores:

                if marcador in sql:

                    raise Exception(
                        f"O marcador {marcador} "
                        "não foi substituído."
                    )

            # ==================================================
            # SEPARAR OS INSERTS
            # ==================================================

            comandos = [
                comando.strip()
                for comando in sql.split(";")
                if comando.strip()
            ]

            if len(comandos) != 6:

                raise Exception(
                    "O arquivo pagamentos_99food.sql "
                    f"deveria conter 6 comandos SQL, "
                    f"mas foram encontrados {len(comandos)}."
                )

            # ==================================================
            # EXECUTAR
            # ==================================================

            cursor = self.conexao.cursor()

            for comando in comandos:

                cursor.execute(comando)

            # ==================================================
            # COMMIT
            # ==================================================

            self.conexao.commit()

            cursor.close()
            cursor = None

            # ==================================================
            # SUCESSO
            # ==================================================

            nome_loja = self.nome_loja_configurada

            messagebox.showinfo(
                "Integração criada",

                "A integração 99Food foi criada "
                "com sucesso!\n\n"

                f"ID da configuração: {self.novo_id}\n"
                f"Nome da loja: {nome_loja}\n\n"

                "Os 6 pagamentos também foram "
                "configurados.\n\n"

                "IMPORTANTE:\n"
                "Reinicie o SERVIDORPEDIDOSWEB.\n\n"

                "Depois da reinicialização, verifique:\n"
                "• Se aparece 'Loja Online'\n"
                "• Se o caixa está aberto\n"
                "• Faça um pedido de teste pelo 99Food"
            )

        except Exception as erro:

            # ==================================================
            # ROLLBACK
            # ==================================================

            try:

                self.conexao.rollback()

            except Exception:
                pass

            if cursor:

                try:
                    cursor.close()

                except Exception:
                    pass

            messagebox.showerror(
                "Erro ao criar pagamentos",

                "Os pagamentos NÃO foram criados.\n\n"

                "A transação foi cancelada.\n\n"

                f"Erro:\n{erro}"
            )


# ==============================================================
# INICIAR PROGRAMA
# ==============================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = Integrador99Food(root)

    root.mainloop()