"""Smoking mode, meat type, and recipe selectors."""
from homeassistant.components.select import SelectEntity
from .const import DOMAIN, MODE_COLD, MEAT_TYPES, RECIPES, COLD_RECIPES
from .entity import GrillEntity

async def async_setup_entry(hass,entry,async_add_entities):
    engine=hass.data[DOMAIN][entry.entry_id]
    entities=[]
    # The operating mode is fixed when this smoker is added. Configure a
    # separate entry for the other physical smoker/mode.
    if entry.data.get("mode") != MODE_COLD:
        entities.extend([
            GrillChoice(entry,"meat_type","Meat type",MEAT_TYPES,{x:x.title() for x in MEAT_TYPES},engine),
            GrillRecipe(entry,engine),
        ])
    else:
        entities.append(GrillRecipe(entry,engine))
    async_add_entities(entities)

class GrillChoice(GrillEntity,SelectEntity):
    def __init__(self,entry,key,name,options,labels,engine):
        super().__init__(entry,key,name); self.key=key; self._options=options; self._labels=labels; self.engine=engine
        self._attr_options=[labels[x] for x in options]
    @property
    def current_option(self):
        value=self.entry.data.get(self.key,self._options[0])
        return self._labels.get(value,self._attr_options[0])
    async def async_select_option(self,option):
        value=next((k for k,v in self._labels.items() if v==option),None)
        if value is None:return
        data=dict(self.entry.data); data[self.key]=value
        self.hass.config_entries.async_update_entry(self.entry,data=data)
        self.async_write_ha_state()
        await self.engine.async_evaluate()

class GrillRecipe(GrillEntity,SelectEntity):
    """Built-in and saved profiles for this smoker."""
    def __init__(self,entry,engine):
        super().__init__(entry,"recipe","Cooking profile"); self.engine=engine
    @property
    def options(self):
        return [v["label"] for v in self.engine.profile_catalog().values()]
    @property
    def current_option(self):
        return self.engine._profile_label()
    async def async_select_option(self,option):
        await self.engine.async_apply_profile(option)
