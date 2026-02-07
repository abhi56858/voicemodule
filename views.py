import os
import speech_recognition as sr
from django.shortcuts import render
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from gtts import gTTS

def index(request):
    return render(request, 'index.html')

def text_to_speech(request):
    audio_url = None
    
    if request.method == 'POST':
        # Get the text from the HTML form
        text = request.POST.get('text_input')
        
        if text:
            # 1. Initialize gTTS
            tts = gTTS(text=text, lang='en')
            
            # 2. AUTO-FIX: Create media folder if it doesn't exist
            if not os.path.exists(settings.MEDIA_ROOT):
                os.makedirs(settings.MEDIA_ROOT)
            
            # 3. Define path to save the file
            filename = 'output.mp3'
            file_path = os.path.join(settings.MEDIA_ROOT, filename)
            
            # 4. Save the audio file
            try:
                tts.save(file_path)
                audio_url = settings.MEDIA_URL + filename
            except Exception as e:
                print(f"Error saving TTS file: {e}")

    return render(request, 'index.html', {'audio_url': audio_url})

def speech_to_text(request):
    text_result = None
    error_message = None

    if request.method == 'POST' and request.FILES.get('audio_file'):
        audio_file = request.FILES['audio_file']
        
        # 1. Save the uploaded file temporarily
        fs = FileSystemStorage()
        filename = fs.save(audio_file.name, audio_file)
        uploaded_file_path = fs.path(filename)

        # 2. Check file format
        # If the user uploads MP3, we warn them instead of crashing
        if not filename.lower().endswith('.wav'):
            error_message = "Please upload a .WAV file. (MP3 files are not supported in this version)"
        else:
            # 3. Process the WAV file
            recognizer = sr.Recognizer()
            try:
                with sr.AudioFile(uploaded_file_path) as source:
                    # Listen to the audio file
                    audio_data = recognizer.record(source)
                    
                    # 4. Convert using Google Speech Recognition
                    text_result = recognizer.recognize_google(audio_data)
            except sr.UnknownValueError:
                error_message = "Could not understand the audio. Please try a clearer recording."
            except sr.RequestError:
                error_message = "Could not connect to Google API. Check your internet."
            except ValueError:
                error_message = "The file is not a valid WAV file. Please use a converter."
            except Exception as e:
                error_message = f"Error processing file: {str(e)}"

    return render(request, 'index.html', {'text_result': text_result, 'error': error_message})