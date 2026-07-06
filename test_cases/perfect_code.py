import math

class Calculator:
    """A clean calculator class."""

    def __init__(self) -> None:
        """Initialize the calculator state."""
        self.result: float = 0.0

    def calculate_circle_area(self, radius: float) -> float:
        """Calculate the area of a circle given its radius.

        Args:
            radius: The radius of the circle.

        Returns:
            The calculated area.
        """
        if radius < 0.0:
            return 0.0
        return math.pi * (radius ** 2)
