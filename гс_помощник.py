import speech_recognition as sr
import os
import subprocess
import sys
import webbrowser

class VoiceAssistant:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Словарь приложений и команд для их открытия
        self.apps = {
            'яндекс': {
                'windows': r'C:\Users\Пользователь\AppData\Local\Yandex\YandexBrowser\Application\browser.exe',
                'linux': 'yandex-browser',
                'mac': 'open -a "Yandex"',
                'web': 'https://yandex.ru'
            },
            'dbd': {
                'windows': r'E:\SteamLibrary\steamapps\common\Dead" "by" "Daylight\DeadByDaylight\Binaries\Win64\DeadByDaylight-Win64-Shipping.exe',  # Dead by Daylight
                'web': 'https://store.steampowered.com/app/381210/Dead_by_Daylight/'
            },
            'dota': {
                'windows': r'C:\Program" "Files" "(x86)\Steam\steamapps\common\dota" "2" "beta\game\bin\win64\dota2.exe',  # Dota 2
                'web': 'https://store.steampowered.com/app/570/Dota_2/'
            },
            'steam': {
                'windows': r'C:\Program" "Files" "(x86)\Steam\steam.exe',
                'linux': 'steam',
                'mac': 'open -a "Steam"'
            },
            'браузер': {
                'windows': 'start chrome',
                'linux': 'google-chrome',
                'mac': 'open -a "Google Chrome"'
            },
            'калькулятор': {
                'windows': 'calc',
                'linux': 'gnome-calculator',
                'mac': 'open -a "Calculator"'
            },
            'блокнот': {
                'windows': 'notepad',
                'linux': 'gedit',
                'mac': 'open -a "TextEdit"'
            }
        }
        
        # Определяем операционную систему
        self.os_type = self.detect_os()
        print(f"Голосовой помощник запущен. Операционная система: {self.os_type}")
        print("Скажите 'помощь' для списка команд или 'стоп' для выхода")
    
    def detect_os(self):
        """Определение операционной системы"""
        if sys.platform.startswith('win'):
            return 'windows'
        elif sys.platform.startswith('linux'):
            return 'linux'
        elif sys.platform.startswith('darwin'):
            return 'mac'
        else:
            return 'unknown'
    
    def listen(self):
        """Прослушивание микрофона и распознавание речи"""
        with self.microphone as source:
            print("\nСлушаю...")
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                print("Обработка...")
                
                text = self.recognizer.recognize_google(audio, language="ru-RU")
                print(f"Распознано: {text}")
                return text.lower()
                
            except sr.WaitTimeoutError:
                print("Время ожидания истекло")
                return None
            except sr.UnknownValueError:
                print("Не удалось распознать речь")
                return None
            except sr.RequestError:
                print("Ошибка сервиса распознавания")
                return None
            except Exception as e:
                print(f"Ошибка: {e}")
                return None
    
    def open_application(self, app_name):
        """Открытие приложения"""
        if app_name in self.apps:
            app_config = self.apps[app_name]
            
            # Пытаемся открыть приложение для текущей ОС
            if self.os_type in app_config:
                command = app_config[self.os_type]
                try:
                    if self.os_type == 'windows':
                        os.system(f'start {command}')
                    elif self.os_type == 'linux':
                        subprocess.Popen(command.split())
                    elif self.os_type == 'mac':
                        os.system(command)
                    print(f"Открываю {app_name}...")
                    return True
                except Exception as e:
                    print(f"Не удалось открыть приложение: {e}")
                    # Пробуем открыть веб-версию
                    if 'web' in app_config:
                        return self.open_web_version(app_name)
            else:
                print(f"Приложение {app_name} не настроено для {self.os_type}")
                # Пробуем открыть веб-версию
                if 'web' in app_config:
                    return self.open_web_version(app_name)
        else:
            print(f"Приложение '{app_name}' не найдено в списке")
            return False
    
    def open_web_version(self, app_name):
        """Открытие веб-версии приложения"""
        if app_name in self.apps and 'web' in self.apps[app_name]:
            print(f"Открываю веб-версию {app_name}...")
            webbrowser.open(self.apps[app_name]['web'])
            return True
        return False
    
    def search_web(self, query):
        """Поиск в интернете"""
        search_query = query.replace('найди', '').replace('поиск', '').strip()
        if search_query:
            url = f"https://yandex.ru/search/?text={search_query}"
            webbrowser.open(url)
            print(f"Ищу: {search_query}")
            return True
        return False
    
    def show_help(self):
        """Показать список доступных команд"""
        print("\nДоступные команды:")
        print("  • 'открой [приложение]' - открыть приложение")
        print("  • 'найди [запрос]' - поиск в Яндексе")
        print("  • 'помощь' - показать это сообщение")
        print("  • 'стоп' или 'выход' - завершить работу")
        print("\nДоступные приложения:")
        for app in self.apps.keys():
            print(f"  • {app}")
        print()
    
    def process_command(self, text):
        """Обработка команды"""
        if not text:
            return False
        
        # Команды управления
        if any(word in text for word in ['стоп', 'выход', 'пока']):
            print("Завершение работы...")
            return True
        
        if 'помощь' in text or 'команды' in text:
            self.show_help()
            return False
        
        # Команды открытия приложений
        if 'открой' in text:
            for app_name in self.apps.keys():
                if app_name in text:
                    self.open_application(app_name)
                    return False
            
            # Если приложение не найдено, пытаемся найти команду 'открой что-то'
            words = text.split()
            if 'открой' in words:
                idx = words.index('открой')
                if idx + 1 < len(words):
                    unknown_app = words[idx + 1]
                    print(f"Приложение '{unknown_app}' не настроено. Попробуйте найти его в браузере.")
                    search_text = f"как открыть {unknown_app} на компьютере"
                    webbrowser.open(f"https://yandex.ru/search/?text={search_text}")
            return False
        
        # Поиск в интернете
        if any(word in text for word in ['найди', 'поиск']):
            self.search_web(text)
            return False
        
        print(f"Команда не распознана: {text}")
        print("Скажите 'помощь' для списка команд")
        return False
    
    def run(self):
        """Запуск голосового помощника"""
        print("\n" + "="*50)
        print("ГОЛОСОВОЙ ПОМОЩНИК")
        print("="*50)
        
        try:
            while True:
                text = self.listen()
                if self.process_command(text):
                    break
        except KeyboardInterrupt:
            print("\nПрограмма прервана пользователем")
        finally:
            print("До свидания!")

if __name__ == "__main__":
    # Проверка наличия необходимых библиотек
    try:
        import speech_recognition
    except ImportError:
        print("Установка необходимых библиотек...")
        os.system('pip install SpeechRecognition')
        os.system('pip install pyttsx3')
        print("Пожалуйста, перезапустите программу")
        sys.exit(1)
    
    assistant = VoiceAssistant()
    assistant.run()