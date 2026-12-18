"""Request bodies. Field names are camelCase on purpose: they are the same names the browser's GameState uses.
Responses are the plain GameState dict (see app/service.py), so they have no schema here."""

from pydantic import BaseModel, ConfigDict, Field


class _In(BaseModel):
    model_config = ConfigDict(extra="forbid")


class DomainIn(_In):
    name: str = Field(max_length=60)
    weight: int = Field(ge=1, le=10)


class IdentityIn(_In):
    nickname: str = Field(max_length=60)
    realName: str = Field(max_length=100)
    dateOfBirth: str = Field(max_length=10)
    gender: str = Field(max_length=20)
    weightKg: float = Field(allow_inf_nan=False)
    heightCm: float = Field(allow_inf_nan=False)


class ProfileIn(IdentityIn):
    """Edit profile. avatarId: a preset "1" to "7", or "up" to keep the uploaded photo. Omit to leave it as is."""

    avatarId: str | None = Field(default=None, max_length=2)


class OnboardingIn(IdentityIn):
    avatarId: str = Field(max_length=2)
    # a data URL, only when avatarId is "up"
    avatarImage: str | None = None
    domains: list[DomainIn] = Field(min_length=1, max_length=20)
    timezone: str | None = Field(default=None, max_length=64)


class AvatarIn(_In):
    image: str


class DailyIn(_In):
    name: str = Field(max_length=200)
    domainId: str = Field(max_length=64)
    rank: str = Field(max_length=2)


class SpecialIn(_In):
    name: str = Field(max_length=200)
    domainId: str = Field(max_length=64)
    rank: str = Field(max_length=2)
    days: int
    note: str | None = Field(default=None, max_length=500)


class PotionIn(_In):
    name: str = Field(max_length=200)
    rank: str = Field(max_length=2)
    price: int
    category: str = Field(max_length=40)
    rule: str = Field(max_length=300)


class DomainNameIn(_In):
    name: str = Field(max_length=60)


class WeightIn(_In):
    weight: int = Field(ge=1, le=10)


class SettingsIn(_In):
    questReminders: bool
    warnings: bool


class DayEndIn(_In):
    dayEnd: str = Field(max_length=5)


class AckIn(_In):
    # The day's end of the report being closed. Omit to close the oldest one.
    endedAt: int | None = None


class DeleteAccountIn(_In):
    confirm: str = Field(max_length=10)


class TitleIn(_In):
    # The title to show under the nickname, or null to show none.
    key: str | None = Field(default=None, max_length=80)


class PushKeysIn(_In):
    p256dh: str = Field(max_length=200)
    auth: str = Field(max_length=100)


class PushSubscribeIn(_In):
    endpoint: str = Field(max_length=2000)
    keys: PushKeysIn


class PushEndpointIn(_In):
    endpoint: str = Field(max_length=2000)
