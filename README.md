Repositorio do projeto final do curso Linux Embarcado Profissional - 2025
Nome aluno: Eduardo Cordeiro Scherrer

Objetivo do projeto: Controle de acesso via identificação RFID.

Componentes do projeto:
    - Display LCD Oled (I2C)
    - Módulo leitor de RFID (SPI)
    - Leds (IO)
    - Botões/Chaves (IO)
    - Buzzer (PWM)
    - Display HDMI (Uso da lib LVGL) (Foi planejado o uso)
    - Teclado via USB (via terminal)
    - Transceiver RS232 com conversor serial para usb (acesso ao terminal)

Comportamentos desejados:
    - LVGL no display SPI
    - Um botão para Cadastrar
    - Um botão para Salvar/Excluir
    - Led Amarelo aceso padrão, espera de alguma interação
    - Led Verde caso o acesso esteja liberado
    - Led Vermelho caso o acesso não esteja liberado
    - Buzzer em uma frequência para acesso liberado
    - Buzzer em outro frequência para acesso não liberado
    - Na interface gráfica:
        - Exibir nome associado ao cartão/tag lido
    
Comportamentos adicionais:
    - Banco de dados SQL (SQLITE3)
        - Se não me engano foi falado no vídeo
        - Porém na apresentação não tem
        - Acredito que seja uma característica bonus
    - Teclado (opcional): usb ou bluetooth
    - Foto no cadastro
    - Mostrar contador da quantidade de acessos

Desenvolvimento:
    Dividido em algumas partes
    1 - Escolha da placa SBC
    2 - Criação da imagem linux para uso (de acordo com o curso)
    3 - Adição de novas funcionalidades como infraestrutura
    4 - Montagem do Hardware
    5 - Teste em etapas de cada bloco
    6 - Integração dos blocos mínimos
    7 - Desenvolvimento da aplicação

1 - Escolha da placa SBC:
    Como eu tinha algumas placas, eu preferi aproveitar.
    A mais parecida com a apresentada no curso foi a RASPBERRY PI 0 W.

2 - Criação da imagem linux para uso (de acordo com o curso)
    Processo de criação do zero, não consegui completamente, imagino que eu tenha chegado bem perto.
    O Uboot subiu, mas no momento de subir a imagem linux, a interface serial não seguia.
    Tentei diversos fóruns, mas ainda não tive sucesso.
    Então preferi seguir o curso.
    Com as ferramentas voltadas para o yocto, segui muito bem, se nenhum problema.
    Dúvidas sanadas na comunidade.

3 - Adição de novas funcionalidades como infraestrutura
    Permitir a conectividade com uma rede.
    Este deu bastante trabalho, recorri muito à fóruns, consulta à comunidade.
    Fiz diversos tipos de configuração com a imagem inicial.
    No fim das contas, era necessário adicionar o serviço de wifi na criação da imagem.
    O que foi adicionado foi relativamente simples.
    Indicação de wifi na receita específica da minha placa.
    Então o serviço wpa_supplicant subiu, mas não conseguia conectar na rede de forma alguma.
    Não obtinha IP.
    Resultado, era o bloqueio da rede da empresa. Testei em outras redes, a conexão foi resolvida.
    Como estava desenvolvendo em alguns lugares, pesquisei sobre deixar algumas redes configuradas.
    Então deixei cadastradas umas 4 redes e níveis de prioridade.
    Habilitei o serviço para subir automaticamente após o boot da placa.
    Assim em qualquer lugar que eu fosse, que eu já conhecia a rede, a placa se conectava.

4 - Montagem do Hardware
    Feita em placa padrão, com o máximo dos componentes possíveis.
    Adquiri o módulo RFID, algumas tags.
    Como no decorrer do curso, o display apresentado foi o OLED via I2C e eu já tinha alguns em mãos, nem comprei.
    Depois revendo o material do projeto que notei que era indicado um display por SPI, então não adiquiri.
    Estava disposto à usar o display q conectava diretamente na HDMI (minha proposta para o projeto)
    Esquemático está anexado.

5 - Teste em etapas de cada bloco
    Todos os blocos funcionaram separadamente, sem problemas.
    Inclusive o teste de LVGL no display HDMI (Hello World de display)

6 - Integração dos blocos mínimos
    Teclas
    Leds
    Buzzer
    Oled I2C
    Módulo RFID
    Na sequencia acima, todos foram funcionando no mesmo programa escrito em python.
    Quando fui adicionar o módulo RFID, este começo a apresentar problemas, estourava o buffer de recepção dos dados.
    Fiz busca exaustiva pra solucionar, não fazia muito sentido (em termos de hardware).
    Pois não tinha compartilhamento de barramento.
    Fui eliminado código pouco a pouco, e quando comentei o código do display OLED, o módulo RFID funcionou.
    Mais uma vez não fazia sentido, pois o LCD é I2C e o módulo RFID é SPI.
    Então com alguma busca, descobri que existe conflito de biblioteca, como as duas usam a lib RPi como base, tinha algo.
    Resultado, troquei a biblioteca do display OLED, utilizei uma própria da raspberry.
    Mas ainda assim, usar estes dois componentes estavam amarrados à configurações da rasp, ou seja, o setmode precisava ser do tipo BOARD, e não BCM. Precisei então mudar algumas definições do meu projeto para ser referenciado ao BOARD.
    Após isso, o desenvolvimento continuou a fluir.

7 - Desenvolvimento da aplicação
    O uso dos componentes mais simples ocorreu bem, somente não fiquei satisfeito com o uso dos botões, pois eu poderia utilizar por callback, mas por algum motivo eu não conseguia instanciar elas, a placa retornava um erro ao configurar o evento.
    Então fiz o debounce como em microcontrolares.
    Duas leituras para cada entrada, separadas por um delay, confirmava que as duas leituras tinham o mesmo resultado.
    Assim validava o estado da chave.
    Buzzer, apesar deste que usei não necessitar de PWM, e somente energizar, configurei um pwm para gerar sons diferentes.
    Atuação do LCD Oled, é basicamente envio de imagem, estas geradas pelo GIMP e deixado no formato "ppm".
    Componentes de software novos, fiz uso de um banco de dados SQLITE3.
    Acabei aprendendo um pouco sobre o uso, e no fim das contas fica mais fácil de manipular dados de cadastro.

Melhorias:
    - Adicionar o display HDMI e usar LVGL para controlar gerar a interface.
    - Utilizar as facilidades de chamadas de função "C" no python.
    - Criar comunicação entre aplicações (socket, IPC)
    - Criação do webserver para permitir armazenar as fotos, como pedido opcional.
