import os
from ultralytics import YOLO

model = YOLO('Models/best.pt')


def analyseImage(imagePath : os.PathLike) -> list[str]:
    """
    Analyses an image and returns the recognised classes
    Args:
        imagePath (os.PathLike): the path of the image to analyse

    Returns:
        List (list[str]): a list of the names of the recognised classes
    """
    results = model.predict(source=imagePath, conf=0.50, save=False)
    if not results:
        return []
    result = results[0]
    class_ids = result.boxes.cls.int().tolist()
    recognized_classes = sorted({result.names[class_id] for class_id in class_ids})
    return recognized_classes


if __name__ == "__main__":
    print(analyseImage('Dataset/images/test/test_000087.jpg'))
