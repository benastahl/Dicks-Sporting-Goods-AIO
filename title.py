import os


class Title:

    def __init__(self):
        self.checkouts = 0
        self.declines = 0

    def Update(self):
        os.system("title DSG MASTER BOT - CHECKOUTS: %s - DECLINES: %s" % (self.checkouts, self.declines))

    def Checkout(self):
        self.checkouts = self.checkouts + 1
        self.Update()

    def Decline(self):
        self.declines = self.declines + 1
        self.Update()

