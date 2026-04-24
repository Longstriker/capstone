from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, BigInteger, Boolean
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Raid(Base):
    __tablename__ = "raids"

    raid_id = Column(String, primary_key=True)
    name = Column(String)
    type = Column(String)
    datetime = Column(DateTime)
    leader_id = Column(BigInteger)
    channel_id = Column(BigInteger)
    message_id = Column(BigInteger)
    guild_id = Column(BigInteger)
    template_id = Column(Integer, ForeignKey("raid_templates.id"), nullable=True)

    roles = relationship("RaidRole", back_populates="raid", cascade="all, delete", passive_deletes=True)
    signups = relationship("RaidSignup", back_populates="raid", cascade="all, delete", passive_deletes=True)
    reserves = relationship("RaidReserve", back_populates="raid", cascade="all, delete", passive_deletes=True)

class RaidRole(Base):
    __tablename__ = "raid_roles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    raid_id = Column(String, ForeignKey("raids.raid_id", ondelete="CASCADE"))
    template_role_id = Column(Integer, ForeignKey("template_roles.id"))

    role_name = Column(String)
    max_count = Column(Integer)
    emoji_id = Column(BigInteger)

    raid = relationship("Raid", back_populates="roles")
    template_role = relationship("TemplateRole", back_populates="raid_roles")

class RaidSignup(Base):
    __tablename__ = "raid_signups"

    raid_id = Column(String, ForeignKey("raids.raid_id", ondelete="CASCADE"), primary_key=True)
    user_id = Column(BigInteger, primary_key=True)
    role_id = Column(Integer, ForeignKey("raid_roles.id"))

    raid = relationship("Raid", back_populates="signups")
    role = relationship("RaidRole")

class RaidReserve(Base):
    __tablename__ = "raid_reserves"

    raid_id = Column(String, ForeignKey("raids.raid_id", ondelete="CASCADE"), primary_key=True)
    user_id = Column(BigInteger, primary_key=True)

    raid = relationship("Raid", back_populates="reserves")

class RaidTemplate(Base):
    __tablename__ = "raid_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    guild_id = Column(BigInteger)
    creator_id = Column(BigInteger)
    is_public = Column(Boolean, default=False)

    roles = relationship("TemplateRole", back_populates="template", cascade="all, delete", passive_deletes=True)

class TemplateRole(Base):
    __tablename__ = "template_roles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    template_id = Column(Integer, ForeignKey("raid_templates.id", ondelete="CASCADE"))
    role_name = Column(String)
    max_count = Column(Integer)
    emoji_id = Column(BigInteger, nullable=True)

    template = relationship("RaidTemplate", back_populates="roles")
    raid_roles = relationship("RaidRole", back_populates="template_role")

class HoneyPot(Base):
    __tablename__ = "honeypot"

    id = Column(Integer, primary_key=True, autoincrement=True)
    message_id = Column(BigInteger)
    channel_id = Column(BigInteger)
    guild_id = Column(BigInteger)

class Logger(Base):
    __tablename__ = "logger"

    id = Column (Integer, primary_key=True, autoincrement=True)
    channel_id = Column(BigInteger)
    guild_id = Column(BigInteger)
    log_channels = Column(Boolean)
    log_emojis = Column(Boolean)
    log_members = Column(Boolean)
    log_messages = Column(Boolean)
    log_moderation = Column(Boolean)
    log_server = Column(Boolean)

class StreamNotify(Base):
    __tablename__ = "stream_notify"

    id = Column (Integer, primary_key=True, autoincrement=True)
    channel_id = Column(BigInteger)
    guild_id = Column(BigInteger)
    streamer = Column(String)
    is_live = Column(Boolean, default=False)

# TODO
# class AIHarvestBot(Base):
#     __tablename__ = "ai_harvest"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     guild_id = Column(BigInteger)
#     channel_id = Column(BigInteger)
#     message_id = Column(BigInteger)
#     user_id = Column(BigInteger)
#     user_name = Column(BigInteger)
#     user_displayname = Column(String)
#     content = Column(String)
#     created_at = Column(DateTime)
