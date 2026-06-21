import json
from channels.generic.websocket import AsyncWebsocketConsumer

class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope.get('user')
        if not user or not user.is_authenticated:
            await self.close()
            return
        self.user = user
        self.group_name = f'user_{self.user.id}'
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        try:
            await self.channel_layer.group_discard(self.group_name, self.channel_name)
        except Exception:
            pass

    # Receive message from WebSocket (not used, but present)
    async def receive(self, text_data=None, bytes_data=None):
        # For future enhancements (client can send pings, actions, etc.)
        pass

    # Handler called by channel layer to send notification
    async def notify(self, event):
        # event['data'] should be a dict
        data = event.get('data', {})
        await self.send(text_data=json.dumps(data))
