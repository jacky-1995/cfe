class Clear:
    '''None means clear to the last cell'''

    def __init__(self,
                 x: int,
                 y: int,
                 x_end: int = None,
                 y_end: int = None) -> None:
        self.x = x
        self.y = y
        self.x_end = x_end
        self.y_end = y_end