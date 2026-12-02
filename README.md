# Raildyne's Unraid templates

Templates for Unraid's Community Applications (the Apps tab), for Raildyne Audio's own images on Docker Hub.

| App | Template | Image |
|---|---|---|
| UV Server, the self-hosted music server for [Ultraviolet](https://raildyne.audio/ultraviolet) | [`templates/uv-server.xml`](templates/uv-server.xml) | [`raildyne/uv-server`](https://hub.docker.com/r/raildyne/uv-server) |

## UV Server

The defaults:

- **Network:** host networking, so Ultraviolet finds the server on the home network and the server sees where each
  request comes from. It listens on port 3650 for Ultraviolet, and its web page on 3660.
- **Ports:** Server port (`UV_PORT`, 3650) and Web page port (`UV_WEB_PORT`, 3660) change them.
- **Music:** your music folder at `/music`, read-only. It becomes a library at the first start, and more are added from
  the app. Editing tags or deleting tracks from the app needs it read-write.
- **Server data:** the server's own folder at `/data`, in appdata. Keep it on a pool, not the array, since its index
  is SQLite.
- **User:** runs as `nobody:users` (99:100), who can read Unraid's shares.

Its web page (Docker → UV-Server → WebUI, `http://<unraid server>:3660/`, home network only) shows the setup code
until the owner account is made, makes that account, and then shows how the server is, with a code for pairing a
phone. The setup code is in the container's log too (Docker → UV-Server → Logs). Then add the server in Ultraviolet:
Settings → Sources → Add a server → UV Server.

The template's source is the server's own repository (`tool/unraid/uv-server.xml`); this copy is the one Community
Applications lists. A change is made there first, then copied here.

### Adding it by hand

Without the Apps tab:
1. Copy `templates/uv-server.xml` to `/boot/config/plugins/dockerMan/templates-user/my-UV-Server.xml` on the Unraid
   server.
2. Docker → Add Container → Template → **UV-Server**.

## Checking the templates

```
python3 scripts/validate.py --check-urls ca_profile.xml templates/*.xml
```

This checks each template and the profile as Community Applications reads them, and that every address in them
answers. The `validate` workflow runs the same check on each push and pull request.

## Licence

The templates and scripts here are under the MIT licence ([LICENSE](LICENSE)). The images they install are under
their own terms: UV Server is closed source and free to run.
