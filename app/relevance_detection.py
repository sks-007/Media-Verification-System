import torch
import torchvision.transforms as transforms
from torchvision.models import mobilenet_v2
from PIL import Image
import numpy as np
import os

# Load pre-trained MobileNetV2 model
model = mobilenet_v2(weights='MobileNet_V2_Weights.DEFAULT')
model.eval()

# Load ImageNet class names from the file located in the same directory
dir_path = os.path.dirname(os.path.realpath(__file__))
classes_path = os.path.join(dir_path, 'imagenet_classes.txt')
with open(classes_path) as f:
    classes = [line.strip() for line in f.readlines()]

# Expanded and weighted dictionary of relevant classes for semantic understanding
RELEVANT_CLASSES = {
    # High-confidence office items
    'office': 95, 'workstation': 95, 'cubicle': 95,
    'conference_room': 90, 'boardroom': 90,
    'desk': 85, 'computer_desk': 85,
    'file_cabinet': 80, 'filing_cabinet': 80,
    'bookcase': 75, 'bookshelf': 75,
    'library': 80,
    'computer_keyboard': 70, 'monitor': 70, 'laptop': 70, 'mouse': 70, 'screen': 70, 'printer': 70,
    
    # General commercial/retail items
    'shop': 65, 'store': 65, 'market': 65,
    
    # Structural/furniture items that are common in offices
    'building': 50, 'room': 50,
    'chair': 65, 'swivel_chair': 80,
    'table': 65, 'conference_table': 85,
    'window': 50, 'sliding_door': 50
}

def get_relevance_score_and_reason(img_cv):
    """
    Analyzes an image for relevance to a commercial space using a pre-trained model.
    It provides a multi-signal score and a detailed reason based on detected objects.
    """
    img_pil = Image.fromarray(np.uint8(img_cv)).convert('RGB')

    preprocess = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])
    input_tensor = preprocess(img_pil)
    input_batch = input_tensor.unsqueeze(0)

    if torch.cuda.is_available():
        input_batch = input_batch.to('cuda')
        model.to('cuda')

    with torch.no_grad():
        output = model(input_batch)

    probabilities = torch.nn.functional.softmax(output[0], dim=0)
    top5_prob, top5_catid = torch.topk(probabilities, 5)

    detected_objects = {}
    highest_score = 0

    # Analyze top 5 predictions for relevant objects
    for i in range(top5_prob.size(0)):
        pred_class_full = classes[top5_catid[i]]
        # Take the primary name for the class
        pred_class_primary = pred_class_full.split(',')[0].replace(' ', '_')

        for relevant_class, score_value in RELEVANT_CLASSES.items():
            if relevant_class in pred_class_primary:
                detected_objects[pred_class_primary.replace('_', ' ')] = score_value
                if score_value > highest_score:
                    highest_score = score_value

    if detected_objects:
        # Sort detected objects by their score for a more informative reason
        sorted_objects = sorted(detected_objects.keys(), key=lambda k: detected_objects[k], reverse=True)
        reason = f"High relevance. Detected objects indicating a commercial space: {', '.join(sorted_objects)}."
        # The final score is the highest score found among the detected relevant objects
        return highest_score, reason
    
    # Fallback for general indoor scenes if no specific objects are found
    top1_class = classes[top5_catid[0]].split(',')[0]
    if 'indoor' in top1_class or 'room' in top1_class:
        return 40, "Moderate relevance. Appears to be an indoor space, but specific commercial objects not detected."

    return 10, f"Low relevance. Does not appear to be a commercial space. Top prediction: {top1_class}."
