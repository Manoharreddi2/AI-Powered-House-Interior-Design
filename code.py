#Importing libraries
import replicate
import os
import urllib.request
import hashlib
from delphifmx import *

# Set the API token for Replicate
os.environ["REPLICATE_API_TOKEN"]=" " // Token
class InteriorDesignApp(Form):
 def _init_(self, owner):
 super()._init_(owner)

# Load Style (Ensure "Air.style" exists in the working directory)
 self.stylemanager = StyleManager(self)
 try:
 self.stylemanager.SetStyleFromFile("Air.style") 

 # Use raw string or double backslashes
 except Exception as e:
 print(f"Error loading style: {e}")
# Set form properties
 self.SetProps(Caption="AI Interior Design Remodel Replicate API", Width=700, Height=450, OnShow=self.form_show, OnClose=self.form_close)
 # Layout for input components
 self.layout_top = Layout(self)
 self.layout_top.SetProps(Parent=self, Align="Top", Height=50)
 self.layout_left = Layout(self)
 self.layout_left.SetProps(Parent=self, Align="Left", Width=300)

 # Label to prompt the user for image upload
 self.prompt_label = Label(self)
 self.prompt_label.SetProps(Parent=self.layout_top,Align="Client", Text="Enter a prompt and select an image:")

 # Memo control for entering the interior design prompt
 self.prompt_memo = Memo(self)
 self.prompt_memo.SetProps(Parent=self.layout_left,Align="Top",Height=60, Text="Enter design prompt here...")

 # Upload button
 self.upload_button = Button(self)
 self.upload_button.SetProps(Parent=self.layout_top,Align="Right",Text="Select Image", OnClick=self.upload_image)

# Image control for the original image display
 self.img_original = ImageControl(self)
 self.img_original.SetProps(Parent=self.layout_left,Align="Client", Width=300, Height=300)
 self.img_remodel = ImageControl(self)
 self.img_remodel.SetProps(Parent=self,Align="Client",Width=300,Height=300)
# Status bar
 self.status_bar = Label(self)
 self.status_bar.SetProps(Parent=self, Align="Bottom", Text="Status: Ready", Height=30)

 # Timer for updating status
 self.timer = Timer(self)
self.timer.Interval = 1000 # Every 1 second
 self.timer.Enabled = False
 self.timer.OnTimer = self.on_timer_tick
 self.prediction = None
 self.original_image_path = None

 def form_show(self, sender):
 self.SetProps(Width=700, Height=450)
 def form_close(self, sender, action):
 self.timer.Enabled = False
 action = "caFree"

 def upload_image(self, sender):
 open_dialog = OpenDialog(self)
 open_dialog.Filter = "Image Files (.png;.jpg;.jpeg)|.png;.jpg;.jpeg"
 open_dialog.Title = "Select an Image"
 if open_dialog.Execute(): 
 file_path = open_dialog.FileName
 self.original_image_path = file_path
 self.img_original.LoadFromFile(file_path)
 self.status_bar.Text = "Status: Uploading and processing image..."
 self.upload_button.Enabled = False

 # Start AI processing
 self.start_remodel(file_path, self.prompt_memo.Text)
 def start_remodel(self, file_path, prompt_text):
      try:
    model = replicate.models.get("adirik/interior-design")
version=model.versions.get("76604baddc85b1b4616e1c6475eca080da339c8875bd4996705440484a6eac38")
       self.prediction = replicate.predictions.create(
 version=version,
   Input={
         "image": open(file_path, "rb"),
 "prompt": prompt_text,
 "output_format": "png",
 "output_quality": 80,
 "negative_prompt": "blurry, illustration, distorted, horror",
 "randomise_seeds": True,
 "return_temp_files": False
 }
 )
 self.timer.Enabled = True # Start checking status
except Exception as e:
 self.status_bar.Text = f"Status: Error - {str(e)}"
 self.upload_button.Enabled = True
 def on_timer_tick(self, sender):
 if self.prediction is None:
 return
 try:
 self.prediction.reload() # Refresh status
 if self.prediction.status == "processing":
 self.status_bar.Text = "Status: Processing..."
 elif self.prediction.status in ["succeeded", "failed", "canceled"]:
 self.timer.Enabled = False # Stop checking
 if self.prediction.status == "succeeded":
 image_url = self.prediction.output
 file_name = "./" + hashlib.md5(image_url.encode()).hexdigest() + ".png"
 urllib.request.urlretrieve(image_url, file_name)

# Display remodeled image
 self.img_remodel.LoadFromFile(file_name)
 self.status_bar.Text = "Status: Remodel complete!"
 else:
 self.status_bar.Text = f"Status: Remodel failed: {self.prediction.status}"
 self.upload_button.Enabled = True
 except Exception as e:
 self.status_bar.Text = f"Status: Error - {str(e)}"
 self.timer.Enabled = False
 self.upload_button.Enabled = True

 def main():
 Application.Initialize()
 Application.Title = "AI Interior Design Remodel + Replicate API"
 form = InteriorDesignApp(Application)
 Application.MainForm = form
 form.Show()
 Application.Run()


if _name_ == "_main_"
    main()
