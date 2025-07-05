import os
from winotify import Notification, audio
from os import getcwd

def Alert(Text):
    icon_path = os.path.join(getcwd(), "logo.png")

    toast = Notification(
        app_id="🟢 J.A.R.V.I.S.",
        title=Text,
        duration="long",
        icon=icon_path if os.path.exists(icon_path) else None
    )

    toast.set_audio(audio.Default, loop=False)


    toast.add_actions(label="Click me", launch="https://www.google.com")
    toast.add_actions(label="Dismiss", launch="https://www.google.com")


    toast.show()

