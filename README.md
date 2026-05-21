# Vision Controller - Valorant Mode 🎮🧠

[![Python Version](https://img.shields.io/badge/python-3.14%2B-blue.svg)](https://www.python.org/)
[![MediaPipe](https://img.shields.io/badge/AI-MediaPipe%20Tasks-green.svg)](https://ai.google.dev/edge/mediapipe/solutions/guide)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.13%2B-orange.svg)](https://opencv.org/)

O **Vision Controller** é um software de visão computacional de alta precisão projetado para converter movimentos e inclinações da cabeça em comandos nativos de teclado. Desenvolvido com foco em **acessibilidade** e soluções de tecnologia assistiva, o projeto permite que pessoas controlem jogos (como o modo de treino do Valorant) ou naveguem pelo sistema operacional completamente sem as mãos.

Diferente de abordagens tradicionais baseadas em detecção de imagem simples (Haar Cascade), este projeto utiliza malhas de marcos faciais tridimensionais, garantindo precisão milimétrica e imunidade a variações bruscas de iluminação.

---

## 🛠️ Desafios de Engenharia & Soluções

Durante o desenvolvimento, duas grandes barreiras técnicas foram superadas:

1. **Compatibilidade com Python 3.14+**: Versões legadas de bibliotecas como `cvzone` e estruturas antigas do `mediapipe.solutions` quebram nativamente no interpretador atual do Python. A solução foi migrar o núcleo do algoritmo para a nova API oficial **MediaPipe Tasks**, garantindo compilação nativa estável.
2. **Bloqueio de Anti-Cheat (Riot Vanguard)**: Emuladores de teclado comuns em Python (como `pyautogui` ou `pydirectinput`) operam em nível de software e são totalmente bloqueados pelo Vanguard a nível de Kernel. Para contornar isso, o projeto implementa a **Windows API (`ctypes`)** para injetar pacotes de input diretamente no buffer de hardware do sistema usando *Scan Codes* (DirectInput).

---

## 🚀 Tecnologias Utilizadas

*   **Python 3.14+**
*   **OpenCV (`opencv-python`):** Captura de vídeo em tempo real, manipulação de matrizes de imagem e renderização da interface gráfica.
*   **MediaPipe Tasks (Google):** Pipeline de Machine Learning para extração de malha facial (*Face Landmarking*) rodando localmente via CPU (XNNPACK delegate).
*   **Windows API (`ctypes`):** Interpolação de estruturas C (`SendInput`, `KeyBdInput`) para simulação de hardware estável.

---

## 🎮 Mapeamento dos Controles

O algoritmo calcula a proporção matemática de deslocamento entre a **ponta do nariz** (ponto central móvel) e o **centro geométrico do rosto** (calculado através da distância vetorial entre as bochechas e o topo da testa). 

| Movimento da Cabeça | Comando Detectado | Tecla de Hardware Injetada |
| :--- | :--- | :--- |
| **Inclinar para a Direita** | `RIGHT` | Seta para a Direita (Move para a direita) |
| **Inclinar para a Esquerda** | `LEFT` | Seta para a Esquerda (Move para a esquerda) |
| **Olhar para Cima** | `UP` | Seta para Cima (Move para frente) |
| **Olhar para Baixo** | `DOWN` | Seta para Baixo (Move para trás) |
| **Manter Reta (Zona Neutra)** | *Nenhum* | Libera todas as chaves (Personagem para) |

> ⚠️ **Mecanismo de Segurança:** Pressionar a tecla `ESC` com o foco na janela da câmera encerra imediatamente a execução do laço, liberando os buffers do Windows e prevenindo que qualquer tecla fique travada de forma infinita no sistema operacional.

---

## 🔧 Configuração e Execução

### 1. Clonar o Repositório e Instalar Dependências
Certifique-se de ter o Python instalado. No terminal do seu projeto, instale os pacotes necessários:
```bash
pip install opencv-python mediapipe