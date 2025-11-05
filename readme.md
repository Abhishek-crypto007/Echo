# EchoSense

**EchoSense** is a real-time accessibility tool designed for **continuous speech-to-text (subtitles)** and **gesture-triggered speech output**, aimed at helping deaf or mute users communicate more effectively. The project combines **speech recognition**, **gesture detection**, **emotion recognition**, and **translation/tts** to create a seamless conversational experience.

---

## Features

- **Live Subtitles**
  - Continuous speech-to-text using Google Speech Recognition.
  - Displayed in real-time for easy reading.

- **Gesture-to-Speech**
  - Recognizes hand gestures via MediaPipe.
  - Converts gestures like thumbs up, fist, open palm into predefined phrases or actions.
  - Can capture snapshots with the "point" gesture.

- **Emotion Detection**
  - Detects facial emotions using the FER library.
  - Overlay emotions on camera feed.

- **Real-time Translation**
  - Translates live speech into your target language using `deep-translator`.
  - Optional TTS playback for translated text.

- **Text-to-Speech**
  - Play translated or recognized text using `gTTS`.

---

## Demo

![Demo Screenshot](screenshot.png) *(replace with your screenshot if available)*

---

## Installation

1. Clone the repository:
    ```bash
    git clone https://github.com/username/EchoSense.git
    cd EchoSense
    ```

2. Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

3. Run the app:
    ```bash
    streamlit run app.py
    ```

---

## Requirements

- Python 3.8+
- `streamlit`
- `opencv-python`
- `mediapipe`
- `pygame`
- `SpeechRecognition`
- `gTTS`
- `fer`
- `deep-translator`

---

## Usage

1. Start the Streamlit app:
    ```bash
    streamlit run app.py
    ```
2. Enable camera for gesture & emotion detection.
3. Start continuous captioning to see live speech-to-text subtitles.
4. Use gestures to trigger speech or actions.
5. Optionally, view translations in your target language and play TTS.

---

## Customization

- Change **target language** in `app.py`:
    ```python
    TARGET_LANG = "ta"  # e.g., 'hi' for Hindi, 'es' for Spanish
    ```

- Add or modify **gesture phrases**:
    ```python
    GESTURE_PHRASES = {
        "thumbs_up": "Yes",
        "thumbs_down": "No",
        "open_palm": "Please stop",
        ...
    }
    ```

---

## Notes / Tips

- Ensure faces and hands are well-lit and centered for optimal detection.
- Speak clearly; background noise may reduce accuracy.
- Emotion detection may be slow on older machines; can be disabled if needed.
- Gesture heuristics are simple rules — accuracy may vary. Consider training a model for production use.

---

## License

MIT License © 2025 [Your Name]

---

## Contributions

Feel free to fork the repo, submit issues, or make pull requests. Any contributions to improve real-time performance, gestures, or translations are welcome!

# Updates

Camera working (gesture and emotion detection), make the right bar speech-->Text (continous captions work)
thats it , if we plan on improving the app there are some ideas:
use a trained dataser for recognition for more accurate results
any other new feature thats unique and useful is found !!
pls lemme know in the whatsapp grp!!
