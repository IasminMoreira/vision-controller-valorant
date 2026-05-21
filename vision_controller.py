import cv2
import os
import time
import ctypes
import mediapipe as mp

# =====================================================================
# SISTEMA DE INPUT DE BAIXO NÍVEL PARA JOGOS COM ANTI-CHEAT (VALORANT)
# =====================================================================
# Mapeamento de Scan Codes do Teclado (DirectInput) para o Valorant reconhecer
KEY_MAP = {
    'up': 0x48,     # Seta para Cima
    'down': 0x50,   # Seta para Baixo
    'left': 0x4B,   # Seta para Esquerda
    'right': 0x4D   # Seta para Direita
}

SendInput = ctypes.windll.user32.SendInput

# Estruturas C necessárias para simular o hardware real do teclado
PUL = ctypes.POINTER(ctypes.c_ulong)
class KeyBdInput(ctypes.Structure):
    _fields_ = [("wVk", ctypes.c_ushort),
                ("wScan", ctypes.c_ushort),
                ("dwFlags", ctypes.c_ulong),
                ("time", ctypes.c_ulong),
                ("dwExtraInfo", PUL)]

class HardwareInput(ctypes.Structure):
    _fields_ = [("uMsg", ctypes.c_ulong),
                ("wParamL", ctypes.c_short),
                ("wParamH", ctypes.c_ushort)]

class MouseInput(ctypes.Structure):
    _fields_ = [("dx", ctypes.c_long),
                ("dy", ctypes.c_long),
                ("mouseData", ctypes.c_ulong),
                ("dwFlags", ctypes.c_ulong),
                ("time", ctypes.c_ulong),
                ("dwExtraInfo", PUL)]

class Input_I(ctypes.Union):
    _fields_ = [("ki", KeyBdInput),
                ("mi", MouseInput),
                ("hi", HardwareInput)]

class Input(ctypes.Structure):
    _fields_ = [("type", ctypes.c_ulong),
                ("ii", Input_I)]

def press_key(key_name):
    """Simula o pressionamento físico da tecla"""
    hex_code = KEY_MAP[key_name]
    extra = ctypes.c_ulong(0)
    ii_ = Input_I()
    ii_.ki = KeyBdInput(0, hex_code, 0x0008, 0, ctypes.pointer(extra)) # 0x0008 = KEYEVENTF_SCANCODE
    x = Input(ctypes.c_ulong(1), ii_)
    ctypes.windll.user32.SendInput(1, ctypes.pointer(x), ctypes.sizeof(x))

def release_key(key_name):
    """Simula a liberação física da tecla"""
    hex_code = KEY_MAP[key_name]
    extra = ctypes.c_ulong(0)
    ii_ = Input_I()
    ii_.ki = KeyBdInput(0, hex_code, 0x0008 | 0x0002, 0, ctypes.pointer(extra)) # 0x0002 = KEYEVENTF_KEYUP
    x = Input(ctypes.c_ulong(1), ii_)
    ctypes.windll.user32.SendInput(1, ctypes.pointer(x), ctypes.sizeof(x))

# =====================================================================
# CONFIGURAÇÃO DO MEDIAPIPE LOCAL
# =====================================================================
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

model_path = "face_landmarker.task"

if not os.path.exists(model_path):
    print(f"\n[ERRO] Arquivo 'face_landmarker.task' nao encontrado em: {os.getcwd()}")
    exit()

print("Carregando modelo do Google...")
options = vision.FaceLandmarkerOptions(
    base_options=python.BaseOptions(model_asset_path=model_path),
    output_face_blendshapes=False,
    output_facial_transformation_matrixes=False,
    num_faces=1
)
detector = vision.FaceLandmarker.create_from_options(options)
print("Modelo carregado com sucesso!")

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

current_key = None

print("\n=== INICIADO MODE VALORANT ===")
print("Abra o Valorant e vá para o The Range (Modo de Treino) para testar!")
print("Pressione 'ESC' na janela da webcam para fechar.")

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        continue

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
    
    detection_result = detector.detect(mp_image)
    command = None

    if detection_result.face_landmarks:
        landmarks = detection_result.face_landmarks[0]
        
        nose = landmarks[1]
        forehead = landmarks[10]
        chin = landmarks[152]
        left_cheek = landmarks[234]
        right_cheek = landmarks[454]

        nose_x = int(nose.x * w)
        nose_y = int(nose.y * h)
        face_center_x = int(((left_cheek.x + right_cheek.x) / 2) * w)
        
        face_height = abs(chin.y - forehead.y) * h
        if face_height == 0: face_height = 1
        nose_ratio_y = ((nose.y - forehead.y) * h) / face_height

        # Desenha na tela para feedback visual
        cv2.circle(frame, (nose_x, nose_y), 5, (0, 0, 255), -1)
        cv2.circle(frame, (face_center_x, nose_y), 4, (255, 255, 0), -1)

        # Configuração de sensibilidade para FPS (ajuste se precisar de mais/menos movimento)
        THRESHOLD_X = 25       
        LOW_THRESHOLD_Y = 0.43  
        HIGH_THRESHOLD_Y = 0.55 

        if nose_x - face_center_x > THRESHOLD_X:
            command = 'right'
        elif face_center_x - nose_x > THRESHOLD_X:
            command = 'left'
        elif nose_ratio_y < LOW_THRESHOLD_Y:
            command = 'up'
        elif nose_ratio_y > HIGH_THRESHOLD_Y:
            command = 'down'

    # GERENCIADOR DE INPUT DE BAIXO NÍVEL
    if command != current_key:
        if current_key:
            release_key(current_key)
        
        current_key = command
        if current_key:
            press_key(current_key)
            print(f"Hardware Input Enviado: {current_key.upper()}")

    status_text = f"TECLA: {current_key.upper()}" if current_key else "STATUS: CENTRALIZADO"
    cv2.putText(frame, status_text, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (20, 255, 57), 2)

    cv2.imshow('Vision Controller - Valorant Mode', frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

if current_key:
    release_key(current_key)
detector.close()
cap.release()
cv2.destroyAllWindows()
print("=== CONTROLLER ENCERRADO ===")