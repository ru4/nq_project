from django.apps import AppConfig


class MainSiteConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "main_site"

    def ready(self):
        from actstream import registry

        registry.register(self.get_model("Client"))
        registry.register(self.get_model("Report"))
        registry.register(self.get_model("TestsIssueReport"))
        # registry.register(self.get_model('Doctor'))
        registry.register(self.get_model("User"))
        registry.register(self.get_model("ClientHeight"))
        # registry.register(self.get_model('ModeratedObject'))
        registry.register(self.get_model("Office"))
        registry.register(self.get_model("Agent"))
        registry.register(self.get_model("Occupation"))

        # from moderation import moderation
        # moderation.register(self.get_model('Doctor'))  # Uses default moderation settings
        # moderation.register(self.get_model('Client'))  # Uses default moderation settings
        # moderation.register(self.get_model('Report'))  # Uses default moderation settings
        # moderation.register(self.get_model('ClientHeight'))  # Uses default moderation settings
