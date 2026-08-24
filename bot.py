import os
import logging
import asyncio
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    CallbackQueryHandler,
    MessageHandler,
    filters
)

# ==================== CONFIGURATION ====================
TOKEN = os.environ.get("BOT_TOKEN")

if not TOKEN:
    logging.error("❌ BOT_TOKEN environment variable is not set!")
    exit(1)

# ==================== LOGGING ====================
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ==================== EVENT DATABASE WITH IMAGES ====================
EVENTS = [
    # Concerts
    {
        "title": "🎵 Taylor Swift - The Eras Tour",
        "category": "🎵 Concert",
        "venue": "Wembley Stadium, London",
        "date": "2026-09-15",
        "time": "19:30",
        "description": "The global pop sensation brings her record-breaking Eras Tour to London for 3 nights only!",
        "price": "£80-£250",
        "image_url": "https://images.unsplash.com/photo-1470229722913-7c0e2dbbafd3?w=800&h=500&fit=crop"
    },
    {
        "title": "🎵 Coldplay - Music of the Spheres World Tour",
        "category": "🎵 Concert",
        "venue": "Etihad Stadium, Manchester",
        "date": "2026-09-22",
        "time": "18:00",
        "description": "Coldplay's spectacular stadium show featuring hits from their latest album and classics.",
        "price": "£65-£200",
        "image_url": "https://images.unsplash.com/photo-1501618669935-81cfa6d6de3b?w=800&h=500&fit=crop"
    },
    {
        "title": "🎵 Beyoncé - Renaissance World Tour",
        "category": "🎵 Concert",
        "venue": "Tottenham Hotspur Stadium, London",
        "date": "2026-10-05",
        "time": "19:00",
        "description": "Queen Bey brings her critically acclaimed Renaissance tour to London. A visual and musical masterpiece!",
        "price": "£75-£300",
        "image_url": "https://images.unsplash.com/photo-1493225457124-a3eb161ffa5f?w=800&h=500&fit=crop"
    },
    {
        "title": "🎵 Ed Sheeran - Mathematics Tour",
        "category": "🎵 Concert",
        "venue": "Principality Stadium, Cardiff",
        "date": "2026-10-15",
        "time": "18:30",
        "description": "Ed Sheeran's intimate acoustic performance with his signature loop station.",
        "price": "£55-£180",
        "image_url": "https://images.unsplash.com/photo-1501386761578-eac5c94b8004?w=800&h=500&fit=crop"
    },
    {
        "title": "🎵 Harry Styles - Love On Tour",
        "category": "🎵 Concert",
        "venue": "O2 Arena, London",
        "date": "2026-11-05",
        "time": "19:00",
        "description": "Harry Styles brings his high-energy Love On Tour to the iconic O2 Arena.",
        "price": "£70-£220",
        "image_url": "https://images.unsplash.com/photo-1501618669935-81cfa6d6de3b?w=800&h=500&fit=crop"
    },
    {
        "title": "🎵 Adele - Weekends With Adele",
        "category": "🎵 Concert",
        "venue": "The Colosseum, Las Vegas",
        "date": "2026-12-10",
        "time": "20:00",
        "description": "Adele's intimate Las Vegas residency featuring powerful vocals and emotional storytelling.",
        "price": "$100-$500",
        "image_url": "https://images.unsplash.com/photo-1470229722913-7c0e2dbbafd3?w=800&h=500&fit=crop"
    },
    
    # Movies
    {
        "title": "🎬 Avatar 3: The Seed Bearer",
        "category": "🎬 Movie",
        "venue": "IMAX Theatres Nationwide",
        "date": "2026-09-18",
        "time": "Various Showtimes",
        "description": "James Cameron returns with the third installment of the epic Avatar saga. The battle for Pandora continues.",
        "price": "£12-£25",
        "image_url": "https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=800&h=500&fit=crop"
    },
    {
        "title": "🎬 Dune: Part Three",
        "category": "🎬 Movie",
        "venue": "Cineworld, Odeon, Vue",
        "date": "2026-10-02",
        "time": "Various Showtimes",
        "description": "Denis Villeneuve concludes his epic Dune trilogy. The final battle for Arrakis.",
        "price": "£10-£20",
        "image_url": "https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=800&h=500&fit=crop"
    },
    {
        "title": "🎬 Mission: Impossible - Dead Reckoning Part 2",
        "category": "🎬 Movie",
        "venue": "Showcase, Everyman, Odeon",
        "date": "2026-10-23",
        "time": "Various Showtimes",
        "description": "Tom Cruise returns as Ethan Hunt in the final Mission: Impossible film. The stakes have never been higher.",
        "price": "£11-£22",
        "image_url": "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=800&h=500&fit=crop"
    },
    {
        "title": "🎬 Disney's Frozen 3",
        "category": "🎬 Movie",
        "venue": "Disney Theatres Nationwide",
        "date": "2026-11-27",
        "time": "Various Showtimes",
        "description": "Elsa and Anna return in the third installment of the beloved Frozen franchise. New adventures await in Arendelle.",
        "price": "£10-£18",
        "image_url": "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=800&h=500&fit=crop"
    },
    {
        "title": "🎬 The Batman Part II",
        "category": "🎬 Movie",
        "venue": "Warner Bros Theatres",
        "date": "2026-12-18",
        "time": "Various Showtimes",
        "description": "Robert Pattinson returns as The Dark Knight. The Riddler is back with a vengeance.",
        "price": "£12-£24",
        "image_url": "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=800&h=500&fit=crop"
    },
    
    # Theater
    {
        "title": "🎭 The Phantom of the Opera - 40th Anniversary",
        "category": "🎭 Theater",
        "venue": "Her Majesty's Theatre, London",
        "date": "2026-09-10",
        "time": "19:30",
        "description": "The longest-running show in Broadway history celebrates 40 years with a spectacular anniversary production.",
        "price": "£30-£150",
        "image_url": "https://images.unsplash.com/photo-1503095396549-807a2a889f94?w=800&h=500&fit=crop"
    },
    {
        "title": "🎭 Hamilton - The Musical",
        "category": "🎭 Theater",
        "venue": "Victoria Palace Theatre, London",
        "date": "2026-09-20",
        "time": "19:30",
        "description": "Lin-Manuel Miranda's groundbreaking musical about American founding father Alexander Hamilton. A cultural phenomenon.",
        "price": "£25-£200",
        "image_url": "https://images.unsplash.com/photo-1503095396549-807a2a889f94?w=800&h=500&fit=crop"
    },
    {
        "title": "🎭 Les Misérables - The Staged Concert",
        "category": "🎭 Theater",
        "venue": "The Sondheim Theatre, London",
        "date": "2026-10-15",
        "time": "19:00",
        "description": "The world's longest-running musical returns with a special staged concert featuring an all-star cast.",
        "price": "£35-£180",
        "image_url": "https://images.unsplash.com/photo-1503095396549-807a2a889f94?w=800&h=500&fit=crop"
    },
    {
        "title": "🎭 Wicked - The Untold Story of the Witches of Oz",
        "category": "🎭 Theater",
        "venue": "Apollo Victoria Theatre, London",
        "date": "2026-11-10",
        "time": "19:30",
        "description": "The hit musical that tells the untold story of Elphaba and Glinda. Defy gravity!",
        "price": "£30-£170",
        "image_url": "https://images.unsplash.com/photo-1503095396549-807a2a889f94?w=800&h=500&fit=crop"
    },
    {
        "title": "🎭 Mamma Mia! - The Musical",
        "category": "🎭 Theater",
        "venue": "Novello Theatre, London",
        "date": "2026-12-05",
        "time": "19:30",
        "description": "The feel-good musical featuring the songs of ABBA. A celebration of love, laughter, and friendship.",
        "price": "£25-£140",
        "image_url": "https://images.unsplash.com/photo-1503095396549-807a2a889f94?w=800&h=500&fit=crop"
    },
    
    # Festivals
    {
        "title": "🎪 Notting Hill Carnival 2026",
        "category": "🎪 Festival",
        "venue": "Notting Hill, London",
        "date": "2026-08-30",
        "time": "10:00-21:00",
        "description": "Europe's largest street festival celebrating Caribbean culture with vibrant parades, music, and delicious food.",
        "price": "Free",
        "image_url": "https://images.unsplash.com/photo-1533587850003-ee8ad2c27e02?w=800&h=500&fit=crop"
    },
    {
        "title": "🎪 Glastonbury Festival 2026",
        "category": "🎪 Festival",
        "venue": "Worthy Farm, Pilton, Somerset",
        "date": "2026-06-24",
        "time": "10:00",
        "description": "The world's most iconic music festival featuring hundreds of artists across multiple stages.",
        "price": "£340",
        "image_url": "https://images.unsplash.com/photo-1533587850003-ee8ad2c27e02?w=800&h=500&fit=crop"
    },
    {
        "title": "🎪 Edinburgh Fringe Festival 2026",
        "category": "🎪 Festival",
        "venue": "Various Venues, Edinburgh",
        "date": "2026-08-04",
        "time": "10:00-23:00",
        "description": "The world's largest arts festival with thousands of shows across theatre, comedy, music, and more.",
        "price": "Pay per show",
        "image_url": "https://images.unsplash.com/photo-1533587850003-ee8ad2c27e02?w=800&h=500&fit=crop"
    },
    
    # Art Exhibitions
    {
        "title": "🎨 Monet & Friends - Immersive Exhibition",
        "category": "🎨 Art",
        "venue": "Tate Modern, London",
        "date": "2026-09-25",
        "time": "10:00-18:00",
        "description": "Experience the works of Claude Monet and his contemporaries in an immersive digital exhibition.",
        "price": "£18-£25",
        "image_url": "https://images.unsplash.com/photo-1499781350541-7783f6c6a0c8?w=800&h=500&fit=crop"
    },
    {
        "title": "🎨 Banksy - The Art of Protest",
        "category": "🎨 Art",
        "venue": "Saatchi Gallery, London",
        "date": "2026-10-10",
        "time": "10:00-20:00",
        "description": "A major retrospective of Banksy's most iconic works exploring themes of politics, war, and social justice.",
        "price": "£15-£22",
        "image_url": "https://images.unsplash.com/photo-1499781350541-7783f6c6a0c8?w=800&h=500&fit=crop"
    },
    {
        "title": "🎨 Van Gogh Alive - The Experience",
        "category": "🎨 Art",
        "venue": "The Lightroom, London",
        "date": "2026-11-15",
        "time": "10:00-19:00",
        "description": "Step inside Van Gogh's paintings in this multi-sensory exhibition featuring his most famous works.",
        "price": "£20-£28",
        "image_url": "https://images.unsplash.com/photo-1499781350541-7783f6c6a0c8?w=800&h=500&fit=crop"
    }
]

# ==================== CATEGORIES ====================
CATEGORIES = {
    "🎵 Concert": "Live music performances and tours",
    "🎬 Movie": "Film releases and special screenings",
    "🎭 Theater": "Plays, musicals, and stage productions",
    "🎪 Festival": "Cultural festivals and community events",
    "🎨 Art": "Exhibitions and gallery shows"
}

# ==================== USER DATA ====================
subscribed_chats: List[int] = []

# ==================== HELPER FUNCTIONS ====================
def get_events_by_category(category: str) -> List[Dict]:
    """Get events by category"""
    return [e for e in EVENTS if e["category"] == category]

def get_today_events() -> List[Dict]:
    """Get events happening today"""
    today = datetime.now().strftime("%Y-%m-%d")
    return [e for e in EVENTS if e["date"] == today]

def get_upcoming_events(days: int = 7) -> List[Dict]:
    """Get upcoming events in next X days"""
    today = datetime.now()
    end_date = today + timedelta(days=days)
    events = []
    for e in EVENTS:
        try:
            event_date = datetime.strptime(e["date"], "%Y-%m-%d")
            if today <= event_date <= end_date:
                events.append(e)
        except:
            continue
    return events

def format_event_caption(event: Dict) -> str:
    """Format event caption for image"""
    return f"""**{event['title']}**

📂 **Category:** {event['category']}
📍 **Venue:** {event['venue']}
📅 **Date:** {event['date']}
⏰ **Time:** {event['time']}
💰 **Price:** {event['price']}

📝 **Description:**
{event['description']}
"""

# ==================== BOT COMMANDS ====================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Welcome message"""
    user = update.effective_user
    user_id = update.effective_chat.id

    if user_id not in subscribed_chats:
        subscribed_chats.append(user_id)

    welcome_text = f"""🎭 **Welcome to Events Calendar Bot!**

Hi {user.first_name}! 👋

Your cultural events calendar for concerts, movies, theater, and more!

🎯 **What we cover:**
• 🎵 Concerts & live music
• 🎬 Movie showtimes & releases
• 🎭 Theater & stage shows
• 🎪 Festivals & community events
• 🎨 Art exhibitions

📌 **Commands:**
/start - Welcome menu
/today - Events happening today (with images)
/upcoming - Upcoming events this week (with images)
/concerts - Concert listings
/movies - Movie showtimes
/theater - Theater & stage shows
/art - Art exhibitions
/festivals - Festival listings
/search - Search for events
/subscribe - Get instant updates & notifications
/help - Need assistance?

🎫 **Find your next event!**
"""

    keyboard = [
        [InlineKeyboardButton("📅 Today's Events", callback_data="today_events")],
        [InlineKeyboardButton("📆 Upcoming Events", callback_data="upcoming_events")],
        [InlineKeyboardButton("🎵 Concerts", callback_data="category_🎵 Concert")],
        [InlineKeyboardButton("🎬 Movies", callback_data="category_🎬 Movie")],
        [InlineKeyboardButton("🎭 Theater", callback_data="category_🎭 Theater")],
        [InlineKeyboardButton("🔔 Subscribe for Updates", callback_data="subscribe")],
        [InlineKeyboardButton("❓ Help", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        welcome_text,
        parse_mode="Markdown",
        reply_markup=reply_markup
    )

async def today_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show today's events with images"""
    events = get_today_events()
    
    if not events:
        await update.message.reply_text(
            "📅 **No events today**\n\nCheck /upcoming for future events!",
            parse_mode="Markdown"
        )
        return
    
    await update.message.reply_text(
        f"📅 **Events Today - {datetime.now().strftime('%B %d, %Y')}**\n\nSending you today's events with images...",
        parse_mode="Markdown"
    )
    
    for event in events:
        try:
            caption = format_event_caption(event)
            await update.message.reply_photo(
                photo=event["image_url"],
                caption=caption,
                parse_mode="Markdown"
            )
            await asyncio.sleep(0.5)
        except Exception as e:
            logger.error(f"Error sending image: {e}")
            # Fallback: send text only
            await update.message.reply_text(
                f"📅 {event['title']}\n📍 {event['venue']} | ⏰ {event['time']}",
                parse_mode="Markdown"
            )
    
    keyboard = [
        [InlineKeyboardButton("📆 Upcoming", callback_data="upcoming_events")],
        [InlineKeyboardButton("🔙 Back", callback_data="back_to_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("✅ That's all for today!", reply_markup=reply_markup)

async def upcoming_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show upcoming events with images"""
    events = get_upcoming_events(7)
    
    if not events:
        await update.message.reply_text(
            "📆 **No upcoming events in the next 7 days**",
            parse_mode="Markdown"
        )
        return
    
    await update.message.reply_text(
        f"📆 **Upcoming Events (Next 7 Days)**\n\nSending you upcoming events with images...",
        parse_mode="Markdown"
    )
    
    for event in events[:5]:
        try:
            caption = format_event_caption(event)
            await update.message.reply_photo(
                photo=event["image_url"],
                caption=caption,
                parse_mode="Markdown"
            )
            await asyncio.sleep(0.5)
        except Exception as e:
            logger.error(f"Error sending image: {e}")
            await update.message.reply_text(
                f"📅 {event['title']}\n📍 {event['venue']} | 📅 {event['date']}",
                parse_mode="Markdown"
            )
    
    if len(events) > 5:
        await update.message.reply_text(f"📌 ... and {len(events) - 5} more events. Use /today for full listings.")
    
    keyboard = [
        [InlineKeyboardButton("📅 Today", callback_data="today_events")],
        [InlineKeyboardButton("🔙 Back", callback_data="back_to_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("✅ That's all for now!", reply_markup=reply_markup)

async def concerts_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show concert listings with images"""
    events = get_events_by_category("🎵 Concert")
    
    if not events:
        await update.message.reply_text("🎵 No concerts available at the moment.")
        return
    
    await update.message.reply_text("🎵 **Concerts & Live Music**\n\nSending you the latest concert listings with images...")
    
    for event in events[:5]:
        try:
            caption = format_event_caption(event)
            await update.message.reply_photo(
                photo=event["image_url"],
                caption=caption,
                parse_mode="Markdown"
            )
            await asyncio.sleep(0.5)
        except Exception as e:
            logger.error(f"Error sending image: {e}")
            await update.message.reply_text(
                f"🎵 {event['title']}\n📍 {event['venue']} | 📅 {event['date']}",
                parse_mode="Markdown"
            )
    
    keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="back_to_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("✅ That's all for concerts!", reply_markup=reply_markup)

async def movies_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show movie listings with images"""
    events = get_events_by_category("🎬 Movie")
    
    if not events:
        await update.message.reply_text("🎬 No movies available at the moment.")
        return
    
    await update.message.reply_text("🎬 **Movie Showtimes & Releases**\n\nSending you the latest movie listings with images...")
    
    for event in events[:5]:
        try:
            caption = format_event_caption(event)
            await update.message.reply_photo(
                photo=event["image_url"],
                caption=caption,
                parse_mode="Markdown"
            )
            await asyncio.sleep(0.5)
        except Exception as e:
            logger.error(f"Error sending image: {e}")
            await update.message.reply_text(
                f"🎬 {event['title']}\n📍 {event['venue']} | 📅 {event['date']}",
                parse_mode="Markdown"
            )
    
    keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="back_to_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("✅ That's all for movies!", reply_markup=reply_markup)

async def theater_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show theater listings with images"""
    events = get_events_by_category("🎭 Theater")
    
    if not events:
        await update.message.reply_text("🎭 No theater shows available at the moment.")
        return
    
    await update.message.reply_text("🎭 **Theater & Stage Shows**\n\nSending you the latest theater listings with images...")
    
    for event in events[:5]:
        try:
            caption = format_event_caption(event)
            await update.message.reply_photo(
                photo=event["image_url"],
                caption=caption,
                parse_mode="Markdown"
            )
            await asyncio.sleep(0.5)
        except Exception as e:
            logger.error(f"Error sending image: {e}")
            await update.message.reply_text(
                f"🎭 {event['title']}\n📍 {event['venue']} | 📅 {event['date']}",
                parse_mode="Markdown"
            )
    
    keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="back_to_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("✅ That's all for theater!", reply_markup=reply_markup)

async def art_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show art exhibitions with images"""
    events = get_events_by_category("🎨 Art")
    
    if not events:
        await update.message.reply_text("🎨 No art exhibitions available at the moment.")
        return
    
    await update.message.reply_text("🎨 **Art Exhibitions & Gallery Shows**\n\nSending you the latest exhibitions with images...")
    
    for event in events[:5]:
        try:
            caption = format_event_caption(event)
            await update.message.reply_photo(
                photo=event["image_url"],
                caption=caption,
                parse_mode="Markdown"
            )
            await asyncio.sleep(0.5)
        except Exception as e:
            logger.error(f"Error sending image: {e}")
            await update.message.reply_text(
                f"🎨 {event['title']}\n📍 {event['venue']} | 📅 {event['date']}",
                parse_mode="Markdown"
            )
    
    keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="back_to_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("✅ That's all for art!", reply_markup=reply_markup)

async def festivals_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show festival listings with images"""
    events = get_events_by_category("🎪 Festival")
    
    if not events:
        await update.message.reply_text("🎪 No festivals available at the moment.")
        return
    
    await update.message.reply_text("🎪 **Festivals & Community Events**\n\nSending you the latest festivals with images...")
    
    for event in events[:5]:
        try:
            caption = format_event_caption(event)
            await update.message.reply_photo(
                photo=event["image_url"],
                caption=caption,
                parse_mode="Markdown"
            )
            await asyncio.sleep(0.5)
        except Exception as e:
            logger.error(f"Error sending image: {e}")
            await update.message.reply_text(
                f"🎪 {event['title']}\n📍 {event['venue']} | 📅 {event['date']}",
                parse_mode="Markdown"
            )
    
    keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="back_to_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("✅ That's all for festivals!", reply_markup=reply_markup)

async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Search for events"""
    await update.message.reply_text(
        "🔍 **Search Events**\n\n"
        "Send me a keyword to search for events.\n\n"
        "Examples:\n"
        "• `concert` - Find concerts\n"
        "• `London` - Events in London\n"
        "• `Taylor Swift` - Specific artist\n"
        "• `musical` - Theater shows",
        parse_mode="Markdown"
    )

async def handle_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle search with images"""
    query = update.message.text.strip().lower()
    
    results = []
    for event in EVENTS:
        if (query in event["title"].lower() or 
            query in event["venue"].lower() or 
            query in event["category"].lower() or
            query in event["description"].lower()):
            results.append(event)
    
    if not results:
        await update.message.reply_text(
            f"🔍 **No events found for '{query}'**\n\n"
            "Try a different keyword or use /categories to browse.",
            parse_mode="Markdown"
        )
        return
    
    await update.message.reply_text(
        f"🔍 **Results for '{query}'**\n\nFound {len(results)} event(s). Sending with images...",
        parse_mode="Markdown"
    )
    
    for event in results[:5]:
        try:
            caption = format_event_caption(event)
            await update.message.reply_photo(
                photo=event["image_url"],
                caption=caption,
                parse_mode="Markdown"
            )
            await asyncio.sleep(0.5)
        except Exception as e:
            logger.error(f"Error sending image: {e}")
            await update.message.reply_text(
                f"**{event['title']}**\n📍 {event['venue']} | 📅 {event['date']}",
                parse_mode="Markdown"
            )

async def subscribe_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Subscribe to instant updates with images"""
    chat_id = update.effective_chat.id
    user = update.effective_user
    
    if chat_id not in subscribed_chats:
        subscribed_chats.append(chat_id)
        
        await update.message.reply_text(
            f"✅ **Subscribed successfully, {user.first_name}!** 🎉\n\n"
            "You'll now receive:\n"
            "🔔 **Instant updates** with images when new events are added\n"
            "📅 **Daily event notifications** with images every morning\n\n"
            "Use /unsubscribe to stop notifications at any time.",
            parse_mode="Markdown"
        )
        
        # Send instant welcome updates with images
        await send_instant_updates(update, context)
        
        logger.info(f"✅ User {chat_id} subscribed")
    else:
        await update.message.reply_text(
            "ℹ️ You're already subscribed!\n\n"
            "You're receiving instant updates and daily notifications with images.",
            parse_mode="Markdown"
        )

async def send_instant_updates(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send instant updates with images right after subscription"""
    today_events = get_today_events()
    upcoming_events = get_upcoming_events(7)[:3]
    
    if today_events:
        await update.message.reply_text(
            "🎭 **Instant Update - Today's Events** 🎭\n\nSending you today's events with images...",
            parse_mode="Markdown"
        )
        for event in today_events[:3]:
            try:
                caption = format_event_caption(event)
                await update.message.reply_photo(
                    photo=event["image_url"],
                    caption=caption,
                    parse_mode="Markdown"
                )
                await asyncio.sleep(0.5)
            except Exception as e:
                logger.error(f"Error sending image: {e}")
                await update.message.reply_text(
                    f"📅 {event['title']}\n📍 {event['venue']} | ⏰ {event['time']}",
                    parse_mode="Markdown"
                )
    
    if upcoming_events:
        await update.message.reply_text(
            "📆 **Coming Up This Week**\n\nSending you upcoming events with images...",
            parse_mode="Markdown"
        )
        for event in upcoming_events:
            try:
                caption = format_event_caption(event)
                await update.message.reply_photo(
                    photo=event["image_url"],
                    caption=caption,
                    parse_mode="Markdown"
                )
                await asyncio.sleep(0.5)
            except Exception as e:
                logger.error(f"Error sending image: {e}")
                await update.message.reply_text(
                    f"📅 {event['title']} - {event['date']}",
                    parse_mode="Markdown"
                )
    
    await update.message.reply_text(
        "🎫 Use /today for all events or /search to find specific events!",
        parse_mode="Markdown"
    )

async def unsubscribe_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Unsubscribe from updates"""
    chat_id = update.effective_chat.id
    
    if chat_id in subscribed_chats:
        subscribed_chats.remove(chat_id)
        await update.message.reply_text(
            "✅ **Unsubscribed from all notifications!**\n\n"
            "You'll no longer receive instant updates or daily notifications.\n"
            "Use /subscribe to re-subscribe anytime.",
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text("ℹ️ You're not subscribed.")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Help command"""
    help_text = """❓ **Help - Events Calendar Bot**

🎭 **How to use:**

1️⃣ **Today's Events:**
   Use /today to see what's happening today (with images)

2️⃣ **Upcoming Events:**
   Use /upcoming to see events in the next 7 days (with images)

3️⃣ **Browse by Category:**
   Use /concerts, /movies, /theater, /art, or /festivals (with images)

4️⃣ **Search Events:**
   Use /search then type a keyword (with images)

5️⃣ **Subscribe for Updates:**
   Use /subscribe to get:
   • 🔔 Instant updates with images
   • 📅 Daily event notifications with images

📌 **Commands:**
/start - Welcome menu
/today - Events today (with images)
/upcoming - Events in 7 days (with images)
/concerts - Concert listings
/movies - Movie showtimes
/theater - Theater shows
/art - Art exhibitions
/festivals - Festival listings
/search - Search for events
/subscribe - Get instant updates & notifications
/unsubscribe - Stop all notifications
/help - This message

🎫 **Find your next cultural event!**
"""

    await update.message.reply_text(help_text, parse_mode="Markdown")

# ==================== CALLBACK HANDLERS ====================
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button clicks"""
    query = update.callback_query
    await query.answer()
    
    if query.data == "today_events":
        await today_command(update, context)
    
    elif query.data == "upcoming_events":
        await upcoming_command(update, context)
    
    elif query.data == "subscribe":
        await subscribe_command(update, context)
    
    elif query.data == "help":
        await help_command(update, context)
    
    elif query.data.startswith("category_"):
        category = query.data.replace("category_", "")
        events = get_events_by_category(category)
        
        if not events:
            await query.message.reply_text(f"No events found for {category}.")
            return
        
        await query.message.reply_text(
            f"**{category} Listings**\n\nSending you the latest with images...",
            parse_mode="Markdown"
        )
        
        for event in events[:5]:
            try:
                caption = format_event_caption(event)
                await query.message.reply_photo(
                    photo=event["image_url"],
                    caption=caption,
                    parse_mode="Markdown"
                )
                await asyncio.sleep(0.5)
            except Exception as e:
                logger.error(f"Error sending image: {e}")
                await query.message.reply_text(
                    f"• **{event['title']}**\n📍 {event['venue']} | 📅 {event['date']}",
                    parse_mode="Markdown"
                )
        
        if len(events) > 5:
            await query.message.reply_text(f"📌 ... and {len(events) - 5} more events.")
        
        keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="back_to_menu")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.message.reply_text("✅ That's all!", reply_markup=reply_markup)
    
    elif query.data == "back_to_menu":
        user = update.effective_user
        welcome_text = f"""🎭 **Welcome back, {user.first_name}!**

What would you like to do?

📌 **Commands:**
/today - Events today (with images)
/upcoming - Events in 7 days (with images)
/concerts - Concert listings
/movies - Movie showtimes
/theater - Theater shows
/search - Search events
/subscribe - Get instant updates
"""
        keyboard = [
            [InlineKeyboardButton("📅 Today's Events", callback_data="today_events")],
            [InlineKeyboardButton("📆 Upcoming Events", callback_data="upcoming_events")],
            [InlineKeyboardButton("🎵 Concerts", callback_data="category_🎵 Concert")],
            [InlineKeyboardButton("🎬 Movies", callback_data="category_🎬 Movie")],
            [InlineKeyboardButton("🎭 Theater", callback_data="category_🎭 Theater")],
            [InlineKeyboardButton("🔔 Subscribe for Updates", callback_data="subscribe")],
            [InlineKeyboardButton("❓ Help", callback_data="help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.message.reply_text(welcome_text, parse_mode="Markdown", reply_markup=reply_markup)

# ==================== DAILY UPDATE JOB ====================
async def send_daily_updates(context: ContextTypes.DEFAULT_TYPE):
    """Send daily event updates with images to all subscribers"""
    if not subscribed_chats:
        return

    today = datetime.now().strftime("%B %d, %Y")
    today_events = get_today_events()
    upcoming_events = get_upcoming_events(7)[:3]
    
    for chat_id in subscribed_chats:
        try:
            # Send header
            await context.bot.send_message(
                chat_id=chat_id,
                text=f"🎭 **Good Morning! Daily Events - {today}**\n\nHere are your events with images:",
                parse_mode="Markdown"
            )
            
            # Send today's events with images
            if today_events:
                await context.bot.send_message(
                    chat_id=chat_id,
                    text="📅 **Events Today:**",
                    parse_mode="Markdown"
                )
                for event in today_events[:3]:
                    try:
                        caption = format_event_caption(event)
                        await context.bot.send_photo(
                            chat_id=chat_id,
                            photo=event["image_url"],
                            caption=caption,
                            parse_mode="Markdown"
                        )
                        await asyncio.sleep(0.5)
                    except Exception as e:
                        logger.error(f"Error sending image to {chat_id}: {e}")
                        await context.bot.send_message(
                            chat_id=chat_id,
                            text=f"• {event['title']}\n📍 {event['venue']} | ⏰ {event['time']}",
                            parse_mode="Markdown"
                        )
                if len(today_events) > 3:
                    await context.bot.send_message(
                        chat_id=chat_id,
                        text=f"📌 + {len(today_events) - 3} more events today! Use /today to see all.",
                        parse_mode="Markdown"
                    )
            else:
                await context.bot.send_message(
                    chat_id=chat_id,
                    text="📅 No events today.",
                    parse_mode="Markdown"
                )
            
            # Send upcoming events with images
            if upcoming_events:
                await context.bot.send_message(
                    chat_id=chat_id,
                    text="📆 **Upcoming Highlights:**",
                    parse_mode="Markdown"
                )
                for event in upcoming_events:
                    try:
                        caption = format_event_caption(event)
                        await context.bot.send_photo(
                            chat_id=chat_id,
                            photo=event["image_url"],
                            caption=caption,
                            parse_mode="Markdown"
                        )
                        await asyncio.sleep(0.5)
                    except Exception as e:
                        logger.error(f"Error sending image to {chat_id}: {e}")
                        await context.bot.send_message(
                            chat_id=chat_id,
                            text=f"• {event['title']} - {event['date']}",
                            parse_mode="Markdown"
                        )
            
            await context.bot.send_message(
                chat_id=chat_id,
                text="🎫 Use /today for full listings or /search to find events!",
                parse_mode="Markdown"
            )
        except Exception as e:
            logger.error(f"Error sending to {chat_id}: {e}")

# ==================== ERROR HANDLER ====================
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log errors"""
    logger.error(f"Update {update} caused error {context.error}")

# ==================== MAIN ====================
async def main():
    """Start the bot"""
    logger.info("🎭 Starting Events Calendar Bot...")
    logger.info(f"📰 {len(EVENTS)} events loaded with images")
    logger.info(f"👥 {len(subscribed_chats)} subscribers")

    # Create application
    application = Application.builder().token(TOKEN).build()

    # Add command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("today", today_command))
    application.add_handler(CommandHandler("upcoming", upcoming_command))
    application.add_handler(CommandHandler("concerts", concerts_command))
    application.add_handler(CommandHandler("movies", movies_command))
    application.add_handler(CommandHandler("theater", theater_command))
    application.add_handler(CommandHandler("art", art_command))
    application.add_handler(CommandHandler("festivals", festivals_command))
    application.add_handler(CommandHandler("search", search_command))
    application.add_handler(CommandHandler("subscribe", subscribe_command))
    application.add_handler(CommandHandler("unsubscribe", unsubscribe_command))
    application.add_handler(CommandHandler("help", help_command))

    # Handle text input for search
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_search))

    # Add callback handler
    application.add_handler(CallbackQueryHandler(callback_handler))

    # Add error handler
    application.add_error_handler(error_handler)

    # Setup job queue for daily updates at 8:00 AM
    job_queue = application.job_queue
    if job_queue:
        job_queue.run_daily(
            send_daily_updates,
            time=datetime.strptime("08:00", "%H:%M").time(),
            name="daily_updates"
        )
        logger.info("⏰ Daily updates scheduled at 8:00 AM")
    else:
        logger.warning("⚠️ JobQueue not available - daily updates disabled")

    # Start the bot
    await application.initialize()
    await application.bot.delete_webhook(drop_pending_updates=True)
    logger.info("✅ Webhook removed, using polling mode")

    await application.start()
    await application.updater.start_polling()

    logger.info("✅ Events Calendar Bot started successfully!")
    logger.info(f"👥 Subscribers: {len(subscribed_chats)}")
    logger.info("🤖 Bot is ready to receive messages")

    # Keep running
    while True:
        await asyncio.sleep(3600)
        logger.info(f"📊 Status: {len(subscribed_chats)} subscribers")

# ==================== ENTRY POINT ====================
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
