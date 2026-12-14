from ultralytics import YOLO

model = YOLO('Models/best.pt')


def analyseImage(imagePath):
    results = model.predict(source=imagePath, conf=0.50, save=False)
    if not results:
        return []
    result = results[0]
    class_ids = result.boxes.cls.int().tolist()
    recognized_classes = sorted({result.names[class_id] for class_id in class_ids})
    return recognized_classes


if __name__ == "__main__":
    print(analyseImage('Dataset/images/test/test_000087.jpg'))
