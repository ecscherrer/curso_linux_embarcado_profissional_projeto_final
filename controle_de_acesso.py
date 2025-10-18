#!/bin/env python3

import RPi.GPIO as GPIO
from time import sleep
from mfrc522 import SimpleMFRC522
import sqlite3
import time
import sys
from luma.core.interface.serial import i2c
from luma.core.render import canvas
from luma.oled.device import ssd1306
from PIL import ImageFont, Image

# Configura Modo e Desabilita Warnings
GPIO.setmode(GPIO.BOARD)
GPIO.setwarnings(False)

# LEDs Hardware Definitions
LED_YELLOW_PIN = 7
LED_GREEN_PIN = 11
LED_RED_PIN = 13

# BUZZER Hardware Definitions
BUZZER_PIN = 32
GPIO.setup(BUZZER_PIN, GPIO.OUT)
p = GPIO.PWM(BUZZER_PIN,1000)

# SWITCHes Hardware Definitions
SW1_ADD_USER_PIN = 15
SW2_SAVE_EXCLUDE_USER_PIN = 16

# RFID reader Hardware Definition
leitorRfid = SimpleMFRC522()

# --- CONFIGURAÇÃO DO DISPLAY ---
# Configura a comunicação I2C (ajuste o endereço se for diferente de 0x3C)
oled = ssd1306(i2c(port=1, address=0x3C), width=128, height=64)

DB_FILE = 'controle_acesso.db'

def inicializar_banco():
    """Garante que o arquivo do banco de dados e a tabela 'Usuarios' existam."""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        # Cria a tabela de usuários se ela ainda não existir
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Usuarios (
                ID INTEGER PRIMARY KEY,
                RFID_UID TEXT UNIQUE NOT NULL,
                Nome TEXT NOT NULL,
                Caminho_Foto TEXT,
                Contador_De_Acesso INTEGER NOT NULL
            )
        ''')
        conn.commit()
        conn.close()
        print("Banco de dados inicializado com sucesso.")
    except sqlite3.Error as e:
        print(f"Erro ao inicializar o banco de dados: {e}")

def mostra_imagem(path):
    # 1. CARREGAR A IMAGEM
    img = Image.open(path)

    # 2. REDIMENSIONAR A IMAGEM
    img.thumbnail(oled.size)

    # 3. CENTRALIZAR A IMAGEM
    fundo = Image.new(oled.mode, oled.size, "black")

    # Calcula as coordenadas para centralizar
    x = (oled.width - img.width) // 2
    y = (oled.height - img.height) // 2

    # Cola a imagem redimensionada no centro do fundo
    fundo.paste(img, (x, y))

    # 4. CONVERTER PARA MONOCROMÁTICO
    imagem_final = fundo.convert(oled.mode)

    # 5. ENVIAR PARA O DISPLAY
    oled.display(imagem_final)

def splash_permitido(ct_blink):
    ct_images = 0

    while ct_images < ct_blink:

        # Display the converted image
        mostra_imagem("images/PERMITIDA.ppm")
        
        # Display the converted image
        mostra_imagem("images/PERMITIDA_INV.ppm")

        ct_images = ct_images + 1

def splash_proibido(ct_blink):
    ct_images = 0

    while ct_images < ct_blink:

        # Display the converted image
        mostra_imagem("images/PROIBIDA.ppm")
        
        # Display the converted image
        mostra_imagem("images/PROIBIDA_INV.ppm")

        ct_images = ct_images + 1

def clear_display():
    # Clear display.
    oled.clear()

def buzzer_low_freq_start():
    p.start(0)
    p.ChangeDutyCycle(50)

def buzzer_stop():
    p.stop()

def buzzer_high_freq_start():
    p.start(0)
    p.ChangeDutyCycle(100)

def rfid_test():
    try:
        while True:
            print("----------------------------")
            print("Aproxime o cartao do leitor:")
            cardid, text = leitorRfid.read()
            print("ID do cartao: ", cardid)
            print("Dados:")
            print(text)
            sleep(1)
    except KeyboardInterrupt:
        raise

def test_sequence():
    buzzer_high_freq()
    splash_permitido(5)
    buzzer_stop()
    clear_display()

    time.sleep(2)

    buzzer_low_freq_start()
    splash_proibido(5)
    buzzer_stop()
    clear_display()

    rfid_test()

def switch_test():
    print("Pressione SW1 para adicionar usuário ou SW2 para salvar/excluir usuário.")
    try:
        while True:
            if sw_is_pressed_debounce(SW1_ADD_USER_PIN):
                print("Botão SW1 pressionado - Adicionar usuário")
                GPIO.output(LED_YELLOW_PIN, GPIO.LOW)  # Acende LED amarelo
            else:
                GPIO.output(LED_YELLOW_PIN, GPIO.HIGH)   # Apaga LED amarelo

            if sw_is_pressed_debounce(SW2_SAVE_EXCLUDE_USER_PIN):
                print("Botão SW2 pressionado - Adicionar usuário")
                GPIO.output(LED_RED_PIN, GPIO.LOW)  # Acende LED amarelo
            else:
                GPIO.output(LED_RED_PIN, GPIO.HIGH)   # Apaga LED amarelo
    except KeyboardInterrupt:
        print("Encerrando programa.")

def led_am_on():
    GPIO.output(LED_YELLOW_PIN, GPIO.LOW)  # Acende LED amarelo

def led_am_off():
    GPIO.output(LED_YELLOW_PIN, GPIO.HIGH)  # Apaga LED amarelo

def led_vd_on():
    GPIO.output(LED_GREEN_PIN, GPIO.LOW)  # Acende LED verde

def led_vd_off():
    GPIO.output(LED_GREEN_PIN, GPIO.HIGH)  # Apaga LED verde
    
def led_vm_on():
    GPIO.output(LED_RED_PIN, GPIO.LOW)  # Acende LED vermelho

def led_vm_off():
    GPIO.output(LED_RED_PIN, GPIO.HIGH)  # apaga LED vermelho

"""Configura os pinos GPIO para LEDs, buzzer e botões."""
def init_hardware():
    # Configura pinos dos LEDs como saída
    GPIO.setup(LED_YELLOW_PIN, GPIO.OUT)
    GPIO.setup(LED_GREEN_PIN, GPIO.OUT)
    GPIO.setup(LED_RED_PIN, GPIO.OUT)

    # Configura pino do buzzer como saída
    GPIO.setup(BUZZER_PIN, GPIO.OUT)

    # Configura pinos dos botões como entrada com pull-up
    GPIO.setup(SW1_ADD_USER_PIN, GPIO.IN, pull_up_down=GPIO.PUD_OFF)
    GPIO.setup(SW2_SAVE_EXCLUDE_USER_PIN, GPIO.IN, pull_up_down=GPIO.PUD_OFF)

    # Tentativa de utilizar interrupções e tratamento de debouce, porém está retornando erro
    # Fail to add event detection on GPIO 22: RuntimeError: No edge detected
    #GPIO.add_event_detect(SW1_ADD_USER_PIN, GPIO.FALLING, callback=switch_cb, bouncetime=300)
    #GPIO.add_event_detect(SW2_SAVE_EXCLUDE_USER_PIN, GPIO.FALLING, callback=switch_cb, bouncetime=300)

    # Inicializa estado inicial dos LEDs
    GPIO.output(LED_YELLOW_PIN, GPIO.LOW)
    GPIO.output(LED_GREEN_PIN, GPIO.HIGH)
    GPIO.output(LED_RED_PIN, GPIO.HIGH)

# leitura por com debouce e retornar o estado da entrada
def sw_is_pressed_debounce(sw):
    sw_state = 0

    if GPIO.input(sw) == GPIO.LOW:
        time.sleep(0.1)
        if GPIO.input(sw) == GPIO.LOW:
            sw_state = 1

    return sw_state

# mostra imagem de apresentação do sistema
def mostra_logo():
    # Display the converted image
    mostra_imagem("images/CONTROLE_DE_ACESSO.ppm")

    time.sleep(2)

    clear_display()

def mostra_identifique():
    # Display the converted image
    mostra_imagem("images/IDENTIFIQUE-SE.ppm")

def mostra_cadastrar():
    # Display the converted image
    mostra_imagem("images/CADASTRAR_PER.ppm")

def mostra_apagar():
    # Display the converted image
    # Precisa criar a imagem
    mostra_imagem("images/APAGAR_PER.ppm")

def mostra_qual_nome():
    # Display the converted image
    mostra_imagem("images/QUAL_SEU_NOME.ppm")

def mostra_cadastro_apagado():
    # Display the converted image
    # Precisa criar a imagem
    mostra_imagem("images/CADASTRO_APAGADO.ppm")

# le tag via RFID
def leitura_tag():
    cardid, text = leitorRfid.read()
    cardid_text = f"{cardid:X}"
    #print("ID do cartao: ",cardid_text)
    #print("Dados: ", text)
    return cardid_text, text

def verificar_acesso(rfid_uid):
    """Consulta o banco de dados e retorna o status de acesso e o nome."""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        # Seleciona o nome, status de acesso e caminho da foto para o RFID_UID
        cursor.execute('''
            SELECT * FROM Usuarios WHERE RFID_UID = ?
        ''', (rfid_uid,))
        
        registro = cursor.fetchone()
        conn.close()
        
        if registro:
            # O formato da tupla será: (ID, RFID_UID, Nome, Caminho_Foto, Contador_De_Acesso)
            print(registro) 
            return registro
            #ID, RFID_UID, Nome, Caminho_Foto, Contador_De_Acesso = registro
            #return {
            #    'id': ID,
            #    'rfid_uid': RFID_UID,
            #    'nome': Nome, 
            #    'numero_de_acessos': Contador_De_Acesso
            #}
            #return {'id': None, 'rfid_uid': None, 'nome': None, 'numero_de_acessos': None}
        else:
            # Se não for encontrado
            print(f"RFID_UID '{rfid_uid}' não encontrado no cadastro.")
            return None


    except sqlite3.Error as e:
        print(f"Erro ao verificar acesso: {e}")
        return {'nome': None, 'status': "ERRO DE BD"}

def incrementar_contador_acesso(rfid_uid):
    """
    Localiza o usuário pelo RFID_UID e incrementa a coluna Contador_De_Acesso em 1.
    """
    # Conecta-se ao banco de dados
    conn = sqlite3.connect(DB_FILE) # Ajuste o nome do arquivo, se necessário
    cursor = conn.cursor()

    # Comando SQL: UPDATE na tabela Usuarios. 
    # Define o novo Contador_De_Acesso como ele mesmo + 1, 
    # onde o RFID_UID corresponde ao valor fornecido.
    sql_update = """
    UPDATE Usuarios
    SET Contador_De_Acesso = Contador_De_Acesso + 1
    WHERE RFID_UID = ?
    """

    try:
        # 1. Executa o comando, passando o RFID_UID como tupla
        cursor.execute(sql_update, (rfid_uid,))
        
        # 2. Confirma a transação
        conn.commit()
        
        # 3. Verifica se alguma linha foi realmente afetada
        if cursor.rowcount > 0:
            print(f"Contador atualizado para o usuário com RFID_UID '{rfid_uid}'.")
            return True
        else:
            print(f"AVISO: Nenhum usuário encontrado com RFID_UID '{rfid_uid}' para atualizar.")
            return False

    except sqlite3.Error as e:
        print(f"Erro ao atualizar o contador: {e}")
        conn.rollback() 
        return False

    finally:
        conn.close()

def cadastrar_usuario(rfid_uid, nome, caminho_foto, contador_de_acesso):
    """Insere um novo usuário no banco de dados."""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO Usuarios (RFID_UID, Nome, Caminho_Foto, Contador_De_Acesso)
            VALUES (?, ?, ?, ?)
        ''', (rfid_uid, nome, caminho_foto, contador_de_acesso))
        
        conn.commit()
        conn.close()
        print(f"Usuário {nome} cadastrado com sucesso!")
        return True
    except sqlite3.IntegrityError:
        print(f"Erro: O cartão RFID {rfid_uid} já está cadastrado.")
        return False
    except sqlite3.Error as e:
        print(f"Erro ao cadastrar usuário: {e}")
        return False
    
def remover_usuario(rfid_uid):
    # Conecta-se ao banco de dados (o arquivo 'cadastro.db' ou o nome do seu arquivo)
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # 1. Comando SQL para deletar
    # DELETE FROM [nome_da_tabela] WHERE [nome_da_coluna] = ?
    sql_delete = 'DELETE FROM Usuarios WHERE RFID_UID = ?'

    try:
        # 2. Executa o comando. O valor da variável 'id_para_deletar' 
        #    é passado como uma tupla e substitui o '?'
        cursor.execute(sql_delete, (rfid_uid,))
        
        # 3. Confirma a transação
        conn.commit()
        
        # Verifica se alguma linha foi realmente deletada
        if cursor.rowcount > 0:
            print(f"Registro com ID {rfid_uid} excluído com sucesso.")
        else:
            print(f"Nenhum registro encontrado com ID {rfid_uid}.")

    except sqlite3.Error as e:
        print(f"Erro ao deletar registro: {e}")
        # Em caso de erro, é bom reverter a operação
        conn.rollback() 

    finally:
        # 4. Fecha a conexão
        conn.close()

class InteracaoUsuario:
    def __init__(self):
        # Estado inicial da máquina
        self.estado_atual = 'INICIO' 
        self.cardid_text = None # Armazena dados do RFID
        self.text = None   # Armazena dados do RFID
        self.dados_acesso = None
        self.sw1_pressed = None
        self.sw2_pressed = None
        
        # Mapeamento de estado para a função de tratamento
        self.transicoes = {
            'INICIO':          self._handle_mostrar_logo,
            'IDENTIFIQUE':     self._handle_mostrar_identifique,
            'LE_TAG':          self._handle_le_tag,
            'CONSULTA_DB':     self._handle_consulta_db,
            'PROIBIDO':        self._handle_proibido,
            'PERMITIDO':       self._handle_permitido,
            'CADASTRAR_ASK':   self._handle_cadastrar_ask,
            'APAGAR_ASK':      self._handle_apagar_ask,
            'CADASTRO_NOVO':   self._handle_cadastro_novo,
            'APAGAR_CADASTRO': self._handle_apagar_cadastro,
        }

    # --- LÓGICA DE TRANSIÇÃO (HANDLERS) ---
    def _handle_mostrar_logo(self):
        """Estado 1: Mostra algo na tela."""
        #self._mostrar_na_tela("Aproxime o cartão")
        mostra_logo()
        
        # Transição: Vai imediatamente para o estado de ESPERAR
        self.estado_atual = 'IDENTIFIQUE'
        print(f"--> Transição para {self.estado_atual}")

    def _handle_mostrar_identifique(self):
        """Estado 2: Mostra algo na tela."""
        mostra_identifique()

        # Transição: Vai imediatamente para o estado de LE_TAG
        self.estado_atual = 'LE_TAG'
        print(f"--> Transição para {self.estado_atual}")

    def _handle_le_tag(self):
        """Estado 3: Leitura da TAG"""
        self.cardid_text, self.text = leitura_tag()

        # Transição: Vai imediatamente para o estado de CONSULTA_DB
        self.estado_atual = 'CONSULTA_DB'
        print(f"--> Transição para {self.estado_atual}")

    def _handle_consulta_db(self):
        """Estado 4: Consulta DB com UID_RFID"""
        print(f"Consultado este UID: {self.cardid_text}")
        self.dados_acesso = verificar_acesso(self.cardid_text)
        # Acessando dados por índice (0=ID, 1=RFID_UID, 2=Nome, 4=Contador_De_Acesso)

        if self.dados_acesso:
            self.estado_atual = 'PERMITIDO'
            nome = self.dados_acesso[2]
            contador = self.dados_acesso[4]

            print(f"\nDetalhes extraídos: Nome: {nome}, Contador: {contador}")
            # INCREMETA CONTADOR DE ACESSO e ATUALIZA DB
            incrementar_contador_acesso(self.cardid_text)

        else:
            # Transição: Vai imediatamente para o estado de PROIBIDO
            self.estado_atual = 'PROIBIDO'
            
        print(f"--> Transição para {self.estado_atual}")

    def _handle_proibido(self):
        """Estado 5: Mostra Proibido, toca Buzzer Low Freq, acende Led Vermelho"""
        led_am_off()
        led_vd_off()
        led_vm_on()
        buzzer_low_freq_start()
        splash_proibido(5)
        buzzer_stop()

        # Transição: Vai imediatamente para o estado de CADASTRAR_ASK
        self.estado_atual = 'CADASTRAR_ASK'
        print(f"--> Transição para {self.estado_atual}")

    def _handle_permitido(self):
        """Estado 6: Mostra Permitido, toca Buzzer High Freq, acende Led Verde"""
        led_am_off()
        led_vm_off()
        led_vd_on()
        buzzer_high_freq_start()
        splash_permitido(5)
        buzzer_stop()

        # Transição: Vai imediatamente para o estado de APAGAR_CADASTRO
        self.estado_atual = 'APAGAR_ASK'
        print(f"--> Transição para {self.estado_atual}")

    def _handle_cadastrar_ask(self):
        """Estado 7: Mostra Cadastrar?"""
        mostra_cadastrar()

        self.sw1_pressed = 0
        self.sw2_pressed = 0

        while self.sw1_pressed == 0 and self.sw2_pressed == 0:
            self.sw1_pressed = sw_is_pressed_debounce(SW1_ADD_USER_PIN)

            if self.sw1_pressed == 0:
                self.sw2_pressed = sw_is_pressed_debounce(SW2_SAVE_EXCLUDE_USER_PIN)

        if self.sw1_pressed == 1:
            print("SW1 Pressionado")

        if self.sw2_pressed == 1:
            print("SW2 Pressionado")

        led_vd_off()
        led_vm_off()
        led_am_on()

        # SW1 vai para CADASTRO_NOVO
        # SW2 não faz nada, só retorna pra IDENTIFIQUE
        if self.sw1_pressed == 1:
            self.estado_atual = 'CADASTRO_NOVO'

        if self.sw2_pressed == 1:
            self.estado_atual = 'IDENTIFIQUE'

        print(f"--> Transição para {self.estado_atual}")

    def _handle_apagar_ask(self):
        """Estado 8: Mostra Apagar?"""
        mostra_apagar()

        self.sw1_pressed = 0
        self.sw2_pressed = 0

        while self.sw1_pressed == 0 and self.sw2_pressed == 0:
            self.sw1_pressed = sw_is_pressed_debounce(SW1_ADD_USER_PIN)

            if self.sw1_pressed == 0:
                self.sw2_pressed = sw_is_pressed_debounce(SW2_SAVE_EXCLUDE_USER_PIN)

        if self.sw1_pressed == 1:
            print("SW1 Pressionado")

        if self.sw2_pressed == 1:
            print("SW2 Pressionado")

        led_vd_off()
        led_vm_off()
        led_am_on()

        # SW1 não faz nada, só retorna pra IDENTIFIQUE
        # SW2, vai para APAGAR_CADASTRO
        if self.sw1_pressed == 1:
            self.estado_atual = 'IDENTIFIQUE'
            
        if self.sw2_pressed == 1:
            self.estado_atual = 'APAGAR_CADASTRO'

        print(f"--> Transição para {self.estado_atual}")

    def _handle_cadastro_novo(self):
        """Estado 9: Cadastro Novo"""
        mostra_qual_nome()

        # Entrar com nome via teclado
        nome = input("Digite seu nome:")
        #self.dados_acesso['nome'] = nome
        
        # Adiciona cadastro no DB
        #(rfid_uid, nome, caminho_foto, liberado=1):
        cadastrar_usuario(self.cardid_text, nome, None, 1)

        # Toca buzzer
        buzzer_high_freq_start()
        time.sleep(2)
        buzzer_stop()

        # Transição: Vai imediatamente para o estado de IDENTIFIQUE
        self.estado_atual = 'IDENTIFIQUE'
        print(f"--> Transição para {self.estado_atual}")
            
    def _handle_apagar_cadastro(self):
        """Estado 10: Apagar Cadastro"""
        mostra_cadastro_apagado()

        # Informa cadastro apagado
        # Apaga cadastro no DB
        remover_usuario(self.cardid_text)
        # Toca buzzer
        buzzer_high_freq_start()
        time.sleep(2)
        buzzer_stop()

        # Transição: Vai imediatamente para o estado de IDENTIFIQUE
        self.estado_atual = 'IDENTIFIQUE'
        print(f"--> Transição para {self.estado_atual}")

    # --- FUNÇÃO PRINCIPAL ---
    def run(self):
        """Loop principal que mantém a máquina de estados funcionando."""
        print(f"Máquina iniciada no estado: {self.estado_atual}")
        try:
            while True:
                # Chama a função de tratamento mapeada para o estado atual
                handler = self.transicoes.get(self.estado_atual)
                if handler:
                    handler()
                else:
                    print(f"ERRO: Estado '{self.estado_atual}' não reconhecido.")
                    time.sleep(5)
                    
                time.sleep(0.1) # Pequeno atraso para evitar consumo excessivo de CPU
        
        except KeyboardInterrupt:
            print("\nMáquina de estados encerrada.")
    



if __name__ == '__main__':
    # 1. Inicializa Hardware
    init_hardware()

    # 2. Inicializa Banco de Dados (cria o arquivo se não existir)
    inicializar_banco()

    # 3. Maquina de Estados do Sistema
    fsm = InteracaoUsuario()
    fsm.run()
    
    #switch_test()






    # 3. Teste dos botões (apenas para demonstração)
    #switch_test()

    # 2. Cadastra um novo usuário
    #cadastrar_usuario(
    #    rfid_uid='C0D1C0RFID123',
    #    nome='Aline Torres',
    #    caminho_foto='/home/pi/fotos/aline.jpg',
    #    liberado=1  # 1 = Liberado, 0 = Bloqueado
    #)
    
    # 3. Simula a leitura de um cartão RFID (cartão cadastrado)
    #dados_acesso = verificar_acesso('C0D1C0RFID123')
    #print(f"\n--- Verificação de Acesso ---")
    #print(f"Usuário: {dados_acesso['nome']}")
    #print(f"Status: {dados_acesso['status']}")
    
    #if dados_acesso['liberado']:
    #    print("Acesso concedido! Abrir porta.")
    #else:
    #    print("Acesso negado. Alerta!")

    # 4. Simula a leitura de um cartão RFID (cartão não cadastrado)
    #dados_acesso_desconhecido = verificar_acesso('CARTAO_DESCONHECIDO')
    #print(f"\n--- Verificação de Acesso ---")
    #print(f"Status: {dados_acesso_desconhecido['status']}")
    #try:
    #    while True:
    #        print("----------------------------")
    #        print("Aproxime o cartao do leitor:")
    #        cardid, text = leitorRfid.read()
    #        print("ID do cartao: ", cardid)
    #        print("Dados:")
    #        print(text)
    #        sleep(1)
    #except KeyboardInterrupt:
    #    raise