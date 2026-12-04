from model import create_model

model = create_model()

print("\n========== FEATURE EXTRACTOR LAYERS ==========")

for index, layer in enumerate(model.features):
    parameters = sum(
        p.numel() for p in layer.parameters()
    )

    print(
        f"Layer {index}: "
        f"{layer.__class__.__name__} | "
        f"Parameters: {parameters:,}"
    )

print("\n========== CLASSIFIER LAYERS ==========")

for index, layer in enumerate(model.classifier):
    print(f"Classifier {index}: {layer}")

print("\n========== TOTAL PARAMETERS ==========")

total = sum(p.numel() for p in model.parameters())

trainable = sum(
    p.numel()
    for p in model.parameters()
    if p.requires_grad
)

print("Total:", f"{total:,}")
print("Trainable:", f"{trainable:,}")