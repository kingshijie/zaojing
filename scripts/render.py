import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from views import *
if bpy.context.scene.get('图版号'):
    from editions import batch
batch(os.getenv('LF_RENDER','output/renders/Longfu_'))
