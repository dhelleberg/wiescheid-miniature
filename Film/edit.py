"""One cut for the review movie and the three corresponding native image sequences."""
from config import *

def edit(profile='Master',review=False):
    s=bpy.data.scenes.new('00  Watch  |  Reference' if review else '03  Edit  |  '+profile)
    format_scene(s,profile)
    r=s.render
    if review:
        r.resolution_x=1280;r.resolution_y=720;s['Profile']='Reference'
    fps=r.fps
    s.view_settings.view_transform='Standard';s.view_settings.look='None'
    s.sequencer_colorspace_settings.name='sRGB'
    r.use_sequencer=True
    r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG'
    r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264'
    if profile=='Master' and not review:
        r.ffmpeg.codec='H265'
        r.image_settings.color_depth='10'
    r.ffmpeg.constant_rate_factor='PERC_LOSSLESS' if profile=='Master' and not review else 'HIGH'
    r.ffmpeg.ffmpeg_preset='GOOD'
    r.ffmpeg.audio_codec='AAC';r.ffmpeg.audio_bitrate=256;r.ffmpeg.audio_mixrate=48000
    r.filepath='//Film/Movies/Wiescheid-'+s['Profile']+'-'
    ed=s.sequence_editor_create()
    if review:
        picture=ed.strips.new_movie('WEB REFERENCE • timing only',str(root/'Media/Flight-reference.mp4'),1,1)
    else:
        picture=ed.strips.new_image(profile+' • finished frames',str(root/profile/'Grade/Shot-0001.png'),1,1)
        for f in range(2,s.frame_end+1):picture.elements.append('Shot-%04d.png'%f)
        picture.frame_final_duration=s.frame_end
    picture.use_float=not review
    picture.blend_type='REPLACE'
    picture.color_tag='COLOR_04'
    assert picture.frame_final_duration==s.frame_end,(picture.frame_final_duration,s.frame_end)
    scale=r.resolution_y/720
    music=ed.strips.new_sound('Abendrunde • original score',str(root/'Media/Abendrunde.wav'),2,1)
    music.volume=.84
    def fade(q,keys):
        for sec,level in keys:
            q.blend_alpha=level
            q.keyframe_insert('blend_alpha',frame=1+round(sec*fps))
    for ch,text,size,y in [(3,'Wiescheid',64,.215),(4,'I N    M I N I A T U R',17,.142)]:
        q=ed.strips.new_effect(name=text,type='TEXT',channel=ch,frame_start=1,length=5*fps)
        q.text=text;q.location=(.064,y);q.anchor_x='LEFT';q.anchor_y='CENTER'
        font='Georgia.ttf' if ch==3 else 'Arial.ttf'
        q.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/'+font,check_existing=True)
        q.font_size=size*scale;q.use_bold=False
        q.color=(1,.974,.88,1) if ch==3 else (1,.84,.56,1)
        q.use_shadow=True;q.shadow_color=(.012,.025,.018,.88)
        q.shadow_blur=.23;q.shadow_offset=.055
        q.use_outline=True;q.outline_color=(.02,.04,.03,.35);q.outline_width=.015
        q.blend_type='ALPHA_OVER';q.color_tag='COLOR_03'
        delay=.18 if ch==4 else 0
        fade(q,[(0,0),(.25+delay,0),(1.05+delay,1),(3.8,1),(4.85,0)])
    q=ed.strips.new_effect(name='Fade to black',type='COLOR',channel=5,frame_start=1+47*fps,length=fps)
    q.color=(0,0,0);q.blend_type='ALPHA_OVER'
    fade(q,[(47,0),(48-1/fps,1)])
    for i,name in enumerate(['Picture','Music','Title','Subtitle','Fade'],1):
        ed.channels[i].name=name
    for strip in ed.strips:strip.select=False
    ed.active_strip=picture
    s.frame_set(1)
    return s
