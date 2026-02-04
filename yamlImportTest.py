import yaml

with open("config.yaml", encoding="utf8") as config_file:
    config_data = yaml.safe_load(config_file)   


BOT_TOKEN = config_data.get('DISCORD_BOT_TOKEN')

print(BOT_TOKEN)