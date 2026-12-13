import { registerDicefestArkanoid } from './widget/DicefestArkanoidElement.js';

registerDicefestArkanoid();

// Optional demo query params so Bitrix auth / season / open states can be previewed directly via URL
const params = new URLSearchParams(window.location.search);
const widget = document.getElementById('game-widget');
if (widget) {
  if (params.get('auth')) {
    widget.setAttribute('auth-token', params.get('auth'));
  }
  if (params.get('season')) {
    widget.setAttribute('season-id', params.get('season'));
  }
  if (params.get('skin')) {
    widget.setAttribute('skin', params.get('skin'));
  }
  if (params.get('open') === '1') {
    widget.setAttribute('open', '');
  }
}
