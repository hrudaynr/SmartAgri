import torch
import torch.nn as nn
from torchvision import models

# ==========================================
# CONFIGURATION
# ==========================================

NUM_CLASSES = 38

# Reduce CPU thread usage for low-memory hosting
torch.set_num_threads(1)


# ==========================================
# CREATE MODEL
# ==========================================

def create_model():

    print("Creating MobileNetV3-Large architecture...")

    # Build architecture without downloading pretrained weights
    model = models.mobilenet_v3_large(
        weights=None
    )

    # Freeze feature extractor
    for parameter in model.features.parameters():
        parameter.requires_grad = False

    # Get classifier input features
    input_features = model.classifier[3].in_features

    # Replace final classifier for 38 classes
    model.classifier[3] = nn.Linear(
        input_features,
        NUM_CLASSES
    )

    print("Model created successfully!")
    print("Architecture: MobileNetV3-Large")
    print("Number of classes:", NUM_CLASSES)

    return model


# ==========================================
# MODEL TEST
# ==========================================

if __name__ == "__main__":

    device = torch.device("cpu")

    model = create_model()

    model.to(device)

    model.eval()

    # Test input
    dummy_input = torch.randn(
        1, 3, 224, 224
    ).to(device)

    # Inference without gradient calculations
    with torch.inference_mode():

        output = model(dummy_input)

    print("\nModel test successful!")

    print("Input shape:", dummy_input.shape)

    print("Output shape:", output.shape)

    # Parameter statistics
    total_parameters = sum(
        parameter.numel()
        for parameter in model.parameters()
    )

    trainable_parameters = sum(
        parameter.numel()
        for parameter in model.parameters()
        if parameter.requires_grad
    )

    print("\nTotal parameters:", total_parameters)

    print("Trainable parameters:", trainable_parameters)

    print("\nModel ready for Smart Agriculture AI!")