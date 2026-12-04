import torch
import torch.nn as nn

from torchvision import models


NUM_CLASSES = 38


def create_model():

    print("Loading MobileNetV3-Large...")

    # Load pretrained MobileNetV3-Large
    weights = models.MobileNet_V3_Large_Weights.DEFAULT

    model = models.mobilenet_v3_large(
        weights=weights
    )

    # Freeze pretrained feature extractor
    for parameter in model.features.parameters():
        parameter.requires_grad = False

    # Get input features of final classifier layer
    input_features = model.classifier[3].in_features

    # Replace classifier for 38 classes
    model.classifier[3] = nn.Linear(
        input_features,
        NUM_CLASSES
    )

    print("Model created successfully!")
    print("Architecture: MobileNetV3-Large")
    print("Number of classes:", NUM_CLASSES)

    return model


if __name__ == "__main__":

    device = torch.device("cpu")

    model = create_model()
    model = model.to(device)

    # Test with a dummy image
    dummy_input = torch.randn(1, 3, 224, 224)

    output = model(dummy_input)

    print("\nModel test successful!")
    print("Input shape:", dummy_input.shape)
    print("Output shape:", output.shape)

    trainable_parameters = sum(
        p.numel()
        for p in model.parameters()
        if p.requires_grad
    )

    total_parameters = sum(
        p.numel()
        for p in model.parameters()
    )

    print("\nTotal parameters:", total_parameters)
    print("Trainable parameters:", trainable_parameters)  