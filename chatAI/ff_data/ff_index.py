
api_index = {

}


#--------------------------------------------------------


image_index = {
    "car engine parts":"<br><img src='static/references/engine2.jpg' style='width:400px;' />",
    "world map":"<br><img src='static/references/world_map.gif' style='width:400px;' />",
    "romote control unit":"<br><img src='static/references/Remotecontrolunit.png' style='width:400px;' />",
    "Powersupply modules fail":"<br><img src='static/references/ADHLB.png' style='width:400px;' />",
    "Radar video absent":"<br><img src='static/references/CTD.png' style='width:400px;' />",
    "ESM pickups absent":"<br><img src='static/references/CTPbutton.png' style='width:400px;' />",
    "ECDIS booting absent":"<br><img src='static/references/ECDIS.png' style='width:400px;' />",
    "SEWSVS booting absent":"<br><img src='static/references/harddisk.png' style='width:400px;' />",
    "LES indicating faults":"<br><img src='static/references/LES.png' style='width:400px;' />",
    "show MPIO part images":"<br><img src='static/references/MPIO.png' style='width:400px;' />",
    "vision master unavailable":"<br><img src='static/references/PC10.png' style='width:400px;' />",
    "DMEC unavailable":"<br><img src='static/references/PCD.png' style='width:400px;' />",
    "show Refurbished wire images":"<br><img src='static/references/Refurbishedwire.png' style='width:400px;' />",
    "Remotecontrolpanel failure":"<br><img src='static/references/Remotecontrolunit.png' style='width:400px;' />",
    "RAWL failure":"<br><img src='static/references/RVIF.png' style='width:400px;' />",
    "UPS failure":"<br><img src='static/references/RVIF-6.png' style='width:400px;' />",
    "Redundant operation":"<br><img src='static/references/SDN_distribution_shutdown.png' style='width:400px;' />",
    "SDN shutdown failure":"<br><img src='static/references/SDN_faulty_shutdown.png' style='width:400px;' />",
    "show SGI images":"<br><img src='static/references/SGI.png' style='width:400px;' />",
    "TWT filament overheating":"<br><img src='static/references/TWT.png' style='width:400px;' />",
    "show VGA images":"<br><img src='static/references/VGA.png' style='width:400px;' />",
    "GPS data unavailable":"<br><img src='static/references/Visionmaster.png' style='width:400px;' />",
}

video_index = {
    "Reciever cabinet video": "static/references/videos/TVR_1249.mp4",
    "Powersupply RAWL video": "static/references/videos/TVR_0935.mp4",
    "Antennacontrolunit video": "static/references/videos/TVR_1250.mp4",
    "Backend transmitterunit video": "static/references/videos/TVR_1251.mp4",
    "Video distribution card": "static/references/videos/TVR_0652.MOV",
}

pdf_index = {
    "radarmonitor operation manual": {
        "url": "static/references/pdfs/radarmonitor_operation.pdf",
        "icon": "static/references/icons/pdf_icon.jpg"
    },
    "system information manual": {
        "url": "static/references/pdfs/systeminformation.pdf",
        "icon": "static/references/icons/pdf_icon.jpg"
    },
    "maintenance manual": {
        "url": "static/references/pdfs/maintenance.pdf",
        "icon": "static/references/icons/pdf_icon.jpg"
    },
    "Maintop Detail manual": {
        "url": "static/references/pdfs/MaintopDetail.pdf",
        "icon": "static/references/icons/pdf_icon.jpg"
    },
    "motor manual": {
        "url": "static/references/pdfs/motor_theoryofoperation.pdf",
        "icon": "static/references/icons/pdf_icon.jpg"
    },
    "radarmonitor manual": {
        "url": "static/references/pdfs/radarmonitor.pdf",
        "icon": "static/references/icons/pdf_icon.jpg"
    },
    "Schematics manual": {
        "url": "static/references/pdfs/schematics_drawings_partlist.pdf",
        "icon": "static/references/icons/pdf_icon.jpg"
    },
}

def display_video(video_path):
    return f"<video width='600' height='400' controls><source src='{video_path}' type='video/mp4'>Your browser does not support the video tag.</video>"

#--------------------------------------------------------

link_var="http://localhost:5010/cabin.html"

# Add 3D model index
model_index = {
    "cabinet model": "http://localhost:5010/cabin.html",
}

def display_3d_model(model_path):
    #webbrowser.open("http://localhost:5010/cabin.html")
    return f"<a href='{link_var}' target='_blank'><u>View 3D model</u></a>"


# def display_defect_image(Path):
#     return f"<a href= '{}' target='_blank'><u>View Defect Image</u></a>"