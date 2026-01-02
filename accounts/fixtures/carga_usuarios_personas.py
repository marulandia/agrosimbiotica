
from django.contrib.auth.models import User

DEFAULT_PASSWORD = "REMOVIDO"

def run():
	usuarios = [
		{
			"username": "juanperez",
			"email": "juan.perez@email.com",
			"first_name": "Juan",
			"last_name": "Pérez",
		},
		{
			"username": "mariagonzalez",
			"email": "maria.gonzalez@email.com",
			"first_name": "María",
			"last_name": "González",
		},
		{
			"username": "carlossoto",
			"email": "carlos.soto@email.com",
			"first_name": "Carlos",
			"last_name": "Soto",
		},
	]
	for u in usuarios:
		u["tipo_usuario"] = "natural"
		user, created = User.objects.get_or_create(
			username=u["username"],
			defaults={
				"email": u["email"],
				"first_name": u["first_name"],
				"last_name": u["last_name"],
				# Si tienes un modelo de perfil, agrega aquí los campos extra
			},
		)
		if created:
			user.set_password(DEFAULT_PASSWORD)
			user.save()
	print(f"✅ {len(usuarios)} usuarios personas cargados. Password: {DEFAULT_PASSWORD}")
