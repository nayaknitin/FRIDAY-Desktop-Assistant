class SpeechToText:
    def listen(self, language='en-IN'):
        import speech_recognition as sr
        recognizer = sr.Recognizer()
        recognizer.operation_timeout = 8
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=4, phrase_time_limit=8)
            return recognizer.recognize_google(audio, language=language)
        except sr.WaitTimeoutError:
            raise RuntimeError('No speech detected. Try again.') from None
        except sr.UnknownValueError:
            raise RuntimeError('I could not understand that. Try again.') from None
        except sr.RequestError:
            raise RuntimeError('Online speech recognition is unavailable. Try typing.') from None
        except OSError as exc:
            raise RuntimeError('Microphone unavailable. Check macOS microphone permissions.') from exc
