# Security setup: Supabase RBAC, device credentials, E2EE and TLS

The application remains in local POC mode until `AUTH_REQUIRED=true`. In POC
mode the existing dashboard and patient page continue to work without login.

## 1. Apply the Supabase schema

1. Open the attached Supabase project.
2. Open **SQL Editor**.
3. Run [`infrastructure/supabase/security.sql`](../infrastructure/supabase/security.sql).
4. In **Authentication > Users**, create each administrator and technician.
5. Copy each user's UUID and insert its `intercom_profiles` record using the
   examples at the bottom of the SQL file.
6. Insert `intercom_room_assignments` records for each technician. Administrators
   automatically have access to every room.

## 2. Register each patient device

Generate a device credential locally:

```powershell
python -c "import hashlib,secrets; k=secrets.token_urlsafe(32); print('KEY=',k); print('HASH=',hashlib.sha256(k.encode()).hexdigest())"
```

Store only the printed hash in `intercom_devices`. Place the original key on the
assigned patient device. The key is shown only once and should be handled as a
secret.

For the patient test page, enter the key in its **Device key** field. For a Pi:

```bash
export INTERCOM_DEVICE_KEY='the-original-device-key'
python patient_endpoint.py --room room-1 --backend https://intercom.hospital.local
```

## 3. Enable production authentication

Set these values in `.env`:

```dotenv
AUTH_REQUIRED=true
ALLOWED_ORIGINS=https://intercom.hospital.local
```

Restart the backend. The technician dashboard will show the Supabase login
screen. Room lists are filtered by `intercom_room_assignments`. Room creation,
deletion and seeding require the `admin` role. Tokens use server-derived roles
and identities; client-submitted technician flags are no longer trusted.

## 4. Enable application-level E2EE

Generate a master key and store it only on the backend:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Then set:

```dotenv
E2EE_ENABLED=true
E2EE_MASTER_KEY=the-generated-value
```

Restart the backend and reconnect all clients. The backend derives a different
key for each room and returns it only after user/device authorization. Both web
clients and the Python patient endpoint enable LiveKit E2EE when the response
contains that key.

This adds application-level media encryption through the LiveKit SFU. The
application backend performs key distribution, so its host and secrets must be
protected. A later clinical-security phase can add external KMS storage, key
rotation and per-session keys.

## 5. HTTPS/WSS deployment

The repaired Compose stack includes backend, frontend, LiveKit, Coturn and Caddy:

```powershell
docker compose up -d --build
```

Caddy exposes the local TLS endpoint at `https://localhost:8443`. It uses an
internal certificate for development. Hospital deployment must replace the
localhost public URL with the approved DNS name, distribute/trust the internal
CA or install an organisation-issued certificate, and set:

```dotenv
LIVEKIT_PUBLIC_URL=wss://intercom.hospital.local
ALLOWED_ORIGINS=https://intercom.hospital.local
```

Do not use the included development LiveKit key, E2EE key, TURN password or
self-signed setup as production secrets.
