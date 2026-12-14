from ultralytics import YOLO

# Charger votre modèle personnalisé
model = YOLO('Models/best.pt')

# Prédire sur une image
results = model.predict(source='Dataset/images/test/test_000087.jpg',  conf=0.50, save=True)